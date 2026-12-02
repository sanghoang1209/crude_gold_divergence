"""Làm sạch, chuẩn hóa đơn vị và thống kê khuyết tật cho bảng dầu thô – vàng."""

import logging

import numpy as np
import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import LoiDuLieuRong, LoiThieuCot

logger = logging.getLogger(__name__)

COT_SO_CAN_EP_KIEU = (
    "value",
    "gold_open",
    "gold_high",
    "gold_low",
    "gold_close",
)


class BoLamSach:
    """Lớp xử lý bốn khuyết tật dữ liệu và thống kê số liệu trước – sau làm sạch."""

    def __init__(self, cau_hinh: CauHinh | None = None) -> None:
        """Khởi tạo BoLamSach với đối tượng cấu hình của dự án."""
        self._cau_hinh = cau_hinh if cau_hinh is not None else CauHinh.tu_tep()

    @property
    def cau_hinh(self) -> CauHinh:
        """Trả về đối tượng CauHinh đang sử dụng ở dạng chỉ đọc."""
        return self._cau_hinh

    @property
    def he_so_gal_sang_bbl(self) -> float:
        """Trả về hệ số quy đổi từ USD/gallon sang USD/thùng."""
        return self._cau_hinh.he_so_gal_sang_bbl

    @staticmethod
    def quy_doi_sang_thung(
        gia: np.ndarray,
        don_vi: np.ndarray,
        don_vi_gallon: str,
        he_so: float,
    ) -> np.ndarray:
        """Quy đổi vector hóa mảng giá từ đơn vị gallon sang thùng bằng NumPy."""
        gia_mang = np.asarray(gia, dtype=float)
        don_vi_chuan = np.char.upper(np.char.strip(np.asarray(don_vi, dtype=str)))
        la_gallon = don_vi_chuan == don_vi_gallon.strip().upper()
        return np.where(la_gallon, gia_mang * he_so, gia_mang)

    def _la_o_thieu(self, cot: pd.Series) -> pd.Series:
        """Xác định mặt nạ Boolean cho các ô rỗng hoặc chuỗi biểu thị thiếu."""
        chuoi_thieu = set(self._cau_hinh.gia_tri_thieu_chuoi)
        da_cat = cot.astype(str).str.strip()
        return cot.isna() | da_cat.isin(chuoi_thieu)

    def _kiem_tra_dau_vao(self, df: pd.DataFrame) -> None:
        """Kiểm tra các edge case lỗi: bảng rỗng, thiếu cột bắt buộc, cột toàn giá trị thiếu."""
        if df.empty:
            raise LoiDuLieuRong("Bang du lieu dau vao rong, khong the lam sach.")

        cot_yeu_cau = self._cau_hinh.cot_bat_buoc["hop_nhat"]
        thieu = [cot for cot in cot_yeu_cau if cot not in df.columns]
        if thieu:
            raise LoiThieuCot(f"Bang du lieu thieu cot bat buoc: {', '.join(thieu)}.")

        for cot in self._cau_hinh.cot_khong_duoc_toan_thieu:
            if cot in df.columns and bool(self._la_o_thieu(df[cot]).all()):
                raise LoiDuLieuRong(f"Cot '{cot}' toan gia tri thieu, khong the lam sach.")

    def _chuan_hoa_thieu_va_khu_trung(self, df: pd.DataFrame) -> pd.DataFrame:
        """Chuẩn hóa chuỗi thiếu về NaN, loại cột dư thừa và khử bản ghi trùng."""
        ban_sao = df.copy()
        for cot in self._cau_hinh.cot_loai_bo:
            if cot in ban_sao.columns:
                ban_sao = ban_sao.drop(columns=[cot])

        for cot in ban_sao.columns:
            can_doi = ban_sao[cot].notna() & self._la_o_thieu(ban_sao[cot])
            if bool(can_doi.any()):
                ban_sao.loc[can_doi, cot] = np.nan

        khoa = list(self._cau_hinh.khoa_trung)
        return ban_sao.drop_duplicates(subset=khoa, keep="first")

    def _ep_kieu_va_bu_ngay_le(self, df: pd.DataFrame) -> pd.DataFrame:
        """Ép kiểu ngày và số thực, sắp xếp theo ngày và bù giá vàng ngày lễ."""
        df["date"] = pd.to_datetime(df["period"], format="%Y-%m-%d", errors="coerce")
        # Nếu lỗi thì = NaT

        df["price_raw_num"] = pd.to_numeric(df["value"], errors="coerce")
        for cot in self._cau_hinh.cot_gia_vang:
            df[cot] = pd.to_numeric(df[cot], errors="coerce")

        so_truoc = len(df)
        df = df.dropna(subset=["date", "price_raw_num"]).copy()
        so_loai = so_truoc - len(df)
        if so_loai > 0:
            logger.info("Loai %d dong loi ngay hoac gia khong ep duoc sang so.", so_loai)

        df = df.sort_values(["date", "series"]).reset_index(drop=True)
        for cot in self._cau_hinh.cot_gia_vang:
            df[cot] = df[cot].ffill()  # forward fill, lấy giá vàng ở phiên trước gần nhất

        so_truoc_vang = len(df)
        df = df.dropna(subset=list(self._cau_hinh.cot_gia_vang)).copy()
        # Drop trường hợp giá trị đầu không có ffill
        so_loai_vang = so_truoc_vang - len(df)
        if so_loai_vang > 0:
            logger.info("Loai %d dong dau bang thieu gia vang khong bu duoc.", so_loai_vang)
        return df

    def _chuan_hoa_don_vi(self, df: pd.DataFrame) -> pd.DataFrame:
        """Chuẩn hóa tên khu vực và quy đổi đơn vị giá năng lượng về $/BBL."""
        df["area_name_clean"] = df["area-name"]
        df["price_usd_per_bbl"] = self.quy_doi_sang_thung(
            gia=df["price_raw_num"].to_numpy(),
            don_vi=df["units"].astype(str).to_numpy(),
            don_vi_gallon=self._cau_hinh.don_vi_gallon,
            he_so=self.he_so_gal_sang_bbl,
        )
        return df

    def xu_ly(self, df: pd.DataFrame) -> pd.DataFrame:
        """Thực hiện toàn bộ quy trình làm sạch trên bản sao của bảng đầu vào."""
        self._kiem_tra_dau_vao(df)
        logger.info("%r bat dau lam sach %d dong.", self, len(df))

        ket_qua = self._chuan_hoa_thieu_va_khu_trung(df)
        ket_qua = self._ep_kieu_va_bu_ngay_le(ket_qua)
        ket_qua = self._chuan_hoa_don_vi(ket_qua)

        cot_ra = [
            "date", "series", "product", "product-name",
            "duoarea", "area_name_clean", "units", "price_raw_num", "price_usd_per_bbl",
            "gold_open", "gold_high", "gold_low", "gold_close",
        ]
        ket_qua = ket_qua[cot_ra].reset_index(drop=True)
        logger.info("%r hoan tat: con %d dong sach.", self, len(ket_qua))
        return ket_qua

    def _dem_gia_tri_thieu(self, khong_trung: pd.DataFrame) -> int:
        """Đếm tổng số ô thiếu trên các cột giữ lại trước khi làm sạch."""
        cot_bo_qua = set(self._cau_hinh.cot_loai_bo)
        cot_bo_qua.add("date_greg")

        tong = 0
        for cot in khong_trung.columns:
            if cot not in cot_bo_qua:
                tong += int(self._la_o_thieu(khong_trung[cot]).sum())
        return tong

    def _dem_kieu_sai(self, truoc: pd.DataFrame) -> int:
        """Đếm số ô có dữ liệu ở cột ngày và các cột giá đang lưu sai kiểu."""
        tong = 0

        if not str(truoc["period"].dtype).startswith("datetime"):  # Kiểm tra kiểu dữ liệu của ngày
            so_o_thieu = int(self._la_o_thieu(truoc["period"]).sum())
            tong += len(truoc) - so_o_thieu

        for cot in COT_SO_CAN_EP_KIEU:
            kieu_so = str(truoc[cot].dtype)
            if not kieu_so.startswith(("int", "float")):
                so_o_thieu = int(self._la_o_thieu(truoc[cot]).sum())
                tong += len(truoc) - so_o_thieu

        return tong

    def thong_ke(self, truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
        """Tính số liệu thống kê bốn loại khuyết tật đã xử lý giữa bảng trước và sau."""
        self._kiem_tra_dau_vao(truoc)
        if sau.empty:
            raise LoiDuLieuRong("Bang du lieu sau lam sach rong, khong the thong ke.")
        khoa = list(self._cau_hinh.khoa_trung)
        so_trung = int(truoc.duplicated(subset=khoa, keep="first").sum())
        khong_trung = truoc.drop_duplicates(subset=khoa, keep="first")

        return {
            "gia_tri_thieu": self._dem_gia_tri_thieu(khong_trung),
            "ban_ghi_trung": so_trung,
            "kieu_sai": self._dem_kieu_sai(khong_trung),
            "danh_muc_chuan_hoa": int((sau["units"] == self._cau_hinh.don_vi_gallon).sum()),
        }

    def __repr__(self) -> str:
        """Trả về chuỗi mô tả đối tượng BoLamSach."""
        return f"{type(self).__name__}(cau_hinh={self._cau_hinh!r})"


def lam_sach(df: pd.DataFrame) -> pd.DataFrame:
    """Làm sạch bảng dữ liệu dầu thô – vàng theo quy tắc trong cau_hinh.yaml."""
    bo_lam_sach = BoLamSach()
    return bo_lam_sach.xu_ly(df)


def thong_ke_lam_sach(truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
    """Thống kê số lượng bốn loại khuyết tật đã xử lý giữa bảng trước và sau làm sạch."""
    bo_lam_sach = BoLamSach()
    return bo_lam_sach.thong_ke(truoc, sau)
