"""Nap va hop nhat du lieu tho tu hai nguon EIA va Gia Vang."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import (
    BoNapDuLieu,
    BoTheoDoiNap,
    LoiCauHinh,
    LoiDuLieuRong,
    LoiNguonDuLieu,
)

logger = logging.getLogger(__name__)


def _doc_csv_chuoi_tho(tep: Path, ten_nguon: str) -> pd.DataFrame:
    """Doc tep CSV dang chuoi tho, giu nguyen cac ky hieu gia tri thieu."""
    if not tep.is_file():
        raise LoiNguonDuLieu(
            f"Khong tim thay tep nguon '{ten_nguon}': {tep}",
            chi_tiet={"nguon": ten_nguon, "duong_dan": str(tep)},
        )
    try:
        return pd.read_csv(tep, dtype=str, keep_default_na=False)
    except pd.errors.EmptyDataError as loi:
        raise LoiDuLieuRong(
            f"Tep nguon '{ten_nguon}' bi rong: {tep}",
            chi_tiet={"nguon": ten_nguon, "duong_dan": str(tep)},
        ) from loi
    except (OSError, pd.errors.ParserError, UnicodeDecodeError) as loi:
        raise LoiNguonDuLieu(
            f"Khong doc duoc tep nguon '{ten_nguon}' tai '{tep}': {loi}",
            chi_tiet={"nguon": ten_nguon, "duong_dan": str(tep)},
        ) from loi


def _kiem_tra_cot_khong_toan_thieu(
    df: pd.DataFrame,
    cac_cot: list[str],
    chuoi_thieu: set[str],
    ten_nguon: str,
    duong_dan: str | Path,
) -> None:
    """Phat LoiDuLieuRong neu mot cot trong yeu chua toan gia tri thieu."""
    for cot in cac_cot:
        if cot in df.columns:
            da_cat = df[cot].astype(str).str.strip()
            if bool((df[cot].isna() | da_cat.isin(chuoi_thieu)).all()):
                raise LoiDuLieuRong(
                    f"Nguon '{ten_nguon}' co cot '{cot}' chua toan gia tri thieu.",
                    chi_tiet={
                        "nguon": ten_nguon,
                        "duong_dan": str(duong_dan),
                        "cot": cot,
                    },
                )


def _lay_danh_sach_chuoi(nhom: dict[str, Any], khoa: str, duong_dan_khoa: str) -> list[str]:
    """Lay va kiem tra danh sach chuoi khong rong tu mapping cau hinh."""
    gia_tri = nhom.get(khoa)
    if not isinstance(gia_tri, list) or not all(isinstance(x, str) for x in gia_tri):
        raise LoiCauHinh(f"Khoa '{duong_dan_khoa}.{khoa}' phai la danh sach chuoi.")
    return list(gia_tri)


class BoNapEia(BoNapDuLieu):
    """Bo nap du lieu tho tu nguon gia dau va nhien lieu U.S. EIA."""

    def __init__(
        self,
        cot_bat_buoc: list[str],
        cot_khong_toan_thieu: list[str],
        chuoi_thieu: list[str],
        bo_theo_doi: BoTheoDoiNap | None = None,
    ) -> None:
        """Khoi tao bo nap du lieu EIA.

        Tham so:
            cot_bat_buoc: Danh sach cot bat buoc phai co trong tep EIA.
            cot_khong_toan_thieu: Cac cot khong duoc phep toan gia tri thieu.
            chuoi_thieu: Tap chuoi bieu dien gia tri thieu can giu nguyen.
            bo_theo_doi: Doi tuong BoTheoDoiNap ghi nhan trang thai nap.

        Tra ve:
            Khong tra ve.

        Ngoai le:
            LoiCauHinh: Khi danh sach cot bat buoc rong hoac lop co so khong hop le.
        """
        if not cot_bat_buoc:
            raise LoiCauHinh("Danh sach 'cot_bat_buoc' cho EIA khong duoc rong.")
        super().__init__(
            ten_nguon="eia",
            cot_bat_buoc=list(cot_bat_buoc),
            bo_theo_doi=bo_theo_doi,
        )
        self._cot_khong_toan_thieu = list(cot_khong_toan_thieu)
        self._chuoi_thieu = set(chuoi_thieu)

    def nap(self, duong_dan: str | Path) -> pd.DataFrame:
        """Doc tep CSV EIA dang chuoi tho, kiem tra cot va giu lai cac cot chuan.

        Tham so:
            duong_dan: Duong dan toi tep CSV du lieu tho EIA.

        Tra ve:
            DataFrame gom cac cot EIA dang chuoi tho, chua ep kieu hay khu trung.

        Ngoai le:
            LoiCauHinh: Khi duong dan rong.
            LoiNguonDuLieu: Khi tep khong ton tai hoac khong doc duoc.
            LoiThieuCot: Khi thieu cot bat buoc.
            LoiDuLieuRong: Khi tep rong hoac cot trong yeu toan gia tri thieu.
        """
        tep = self.chuan_hoa_duong_dan(duong_dan)
        df = _doc_csv_chuoi_tho(tep, self.ten_nguon)
        df = self.kiem_tra_bang(df, tep)
        _kiem_tra_cot_khong_toan_thieu(
            df,
            self._cot_khong_toan_thieu,
            self._chuoi_thieu,
            self.ten_nguon,
            tep,
        )
        ket_qua = df[self.cot_bat_buoc].copy()
        self._du_lieu_gan_nhat = ket_qua
        return ket_qua


class BoNapVang(BoNapDuLieu):
    """Bo nap du lieu tho tu nguon gia vang the gioi Hugging Face."""

    def __init__(
        self,
        cot_bat_buoc: list[str],
        cot_khong_toan_thieu: list[str],
        doi_ten_cot: dict[str, str],
        chuoi_thieu: list[str],
        bo_theo_doi: BoTheoDoiNap | None = None,
    ) -> None:
        """Khoi tao bo nap du lieu Gia Vang.

        Tham so:
            cot_bat_buoc: Danh sach cot bat buoc phai co trong tep Vang.
            cot_khong_toan_thieu: Cac cot khong duoc phep toan gia tri thieu.
            doi_ten_cot: Anh xa doi ten cot Vang tranh trung khi hop nhat.
            chuoi_thieu: Tap chuoi bieu dien gia tri thieu can giu nguyen.
            bo_theo_doi: Doi tuong BoTheoDoiNap ghi nhan trang thai nap.

        Tra ve:
            Khong tra ve.

        Ngoai le:
            LoiCauHinh: Khi danh sach cot bat buoc rong hoac lop co so khong hop le.
        """
        if not cot_bat_buoc:
            raise LoiCauHinh("Danh sach 'cot_bat_buoc' cho Vang khong duoc rong.")
        super().__init__(
            ten_nguon="vang",
            cot_bat_buoc=list(cot_bat_buoc),
            bo_theo_doi=bo_theo_doi,
        )
        self._cot_khong_toan_thieu = list(cot_khong_toan_thieu)
        self._doi_ten_cot = dict(doi_ten_cot)
        self._chuoi_thieu = set(chuoi_thieu)

    def nap(self, duong_dan: str | Path) -> pd.DataFrame:
        """Doc tep CSV Gia Vang dang chuoi tho, kiem tra va doi ten cot.

        Tham so:
            duong_dan: Duong dan toi tep CSV du lieu tho Gia Vang.

        Tra ve:
            DataFrame gom cac cot Gia Vang dang chuoi tho da doi ten chuan.

        Ngoai le:
            LoiCauHinh: Khi duong dan rong.
            LoiNguonDuLieu: Khi tep khong ton tai hoac khong doc duoc.
            LoiThieuCot: Khi thieu cot bat buoc.
            LoiDuLieuRong: Khi tep rong hoac cot trong yeu toan gia tri thieu.
        """
        tep = self.chuan_hoa_duong_dan(duong_dan)
        df = _doc_csv_chuoi_tho(tep, self.ten_nguon)
        df = self.kiem_tra_bang(df, tep)
        _kiem_tra_cot_khong_toan_thieu(
            df,
            self._cot_khong_toan_thieu,
            self._chuoi_thieu,
            self.ten_nguon,
            tep,
        )
        ket_qua = df[self.cot_bat_buoc].rename(columns=self._doi_ten_cot).copy()
        self._du_lieu_gan_nhat = ket_qua
        return ket_qua


class BoHopNhatDuLieu:
    """Lop hop nhat du lieu tho tu hai bo nap EIA va Gia Vang."""

    def __init__(
        self,
        bo_nap_eia: BoNapDuLieu,
        bo_nap_vang: BoNapDuLieu,
        cau_hinh: CauHinh | None = None,
    ) -> None:
        """Khoi tao bo hop nhat voi quan he chua hai bo nap nguon.

        Tham so:
            bo_nap_eia: Doi tuong bo nap du lieu EIA.
            bo_nap_vang: Doi tuong bo nap du lieu Gia Vang.
            cau_hinh: Doi tuong CauHinh cua du an; mac dinh doc cau_hinh.yaml.

        Tra ve:
            Khong tra ve.

        Ngoai le:
            LoiCauHinh: Khi thieu khoa cau hinh bat buoc cho khau nap/hop nhat.
        """
        self._bo_nap_eia = bo_nap_eia
        self._bo_nap_vang = bo_nap_vang
        self._cau_hinh = cau_hinh if cau_hinh is not None else CauHinh()
        self._kiem_tra_cau_hinh_nap()

    @property
    def cau_hinh(self) -> CauHinh:
        """Tra ve doi tuong CauHinh dang su dung.

        Tham so:
            Khong co.

        Tra ve:
            Doi tuong CauHinh.

        Ngoai le:
            Khong phat sinh.
        """
        return self._cau_hinh

    @property
    def cot_dau_ra(self) -> list[str]:
        """Tra ve danh sach cot dau ra theo khoa 'nap.cot_dau_ra' trong cau hinh.

        Tham so:
            Khong co.

        Tra ve:
            Danh sach ten cot cua bang hop nhat tho.

        Ngoai le:
            LoiCauHinh: Khi thieu hoac sai dinh dang 'nap.cot_dau_ra'.
        """
        nhom_nap = self._cau_hinh.du_lieu.get("nap")
        if not isinstance(nhom_nap, dict):
            raise LoiCauHinh("Thieu nhom 'nap' trong cau hinh.")
        return _lay_danh_sach_chuoi(nhom_nap, "cot_dau_ra", "nap")

    def _kiem_tra_cau_hinh_nap(self) -> None:
        """Kiem tra cac khoa bat buoc trong CauHinh().du_lieu cho khau nap/hop nhat."""
        du_lieu = self._cau_hinh.du_lieu
        cau_truc = du_lieu.get("cau_truc_du_lieu")
        if not isinstance(cau_truc, dict):
            raise LoiCauHinh("Thieu nhom 'cau_truc_du_lieu' trong cau hinh.")

        khoa_hop_nhat = cau_truc.get("cot_khoa_hop_nhat")
        if not isinstance(khoa_hop_nhat, list) or len(khoa_hop_nhat) != 2:
            raise LoiCauHinh(
                "Khoa 'cau_truc_du_lieu.cot_khoa_hop_nhat' phai gom dung 2 ten cot."
            )

        gia_tri_thieu = cau_truc.get("gia_tri_thieu")
        if not isinstance(gia_tri_thieu, dict) or "bieu_dien" not in gia_tri_thieu:
            raise LoiCauHinh(
                "Thieu khoa 'cau_truc_du_lieu.gia_tri_thieu.bieu_dien' trong cau hinh."
            )

        nhom_nap = du_lieu.get("nap")
        if not isinstance(nhom_nap, dict):
            raise LoiCauHinh("Thieu nhom 'nap' trong cau hinh.")

        cot_dau_ra = _lay_danh_sach_chuoi(nhom_nap, "cot_dau_ra", "nap")
        if not cot_dau_ra:
            raise LoiCauHinh("Khoa 'nap.cot_dau_ra' khong duoc rong.")

    def _xac_dinh_hai_tep_nguon(self, duong_dan: str | Path) -> tuple[Path, Path]:
        """Ghep ten tep tu cau hinh voi thu muc nguon duoc truyen vao."""
        thu_muc = BoNapDuLieu.chuan_hoa_duong_dan(duong_dan)
        if not thu_muc.is_dir():
            raise LoiNguonDuLieu(
                f"Duong dan nguon phai la thu muc chua cac tep tho: {thu_muc}",
                chi_tiet={"duong_dan": str(thu_muc)},
            )
        ten_eia = self._cau_hinh.lay_duong_dan("tep", "eia_tho").name
        ten_vang = self._cau_hinh.lay_duong_dan("tep", "vang_tho").name
        return thu_muc / ten_eia, thu_muc / ten_vang

    def hop_nhat(self, duong_dan: str | Path) -> pd.DataFrame:
        """Nap hai nguon du lieu tho va ghep left join theo khoa ngay.

        Tham so:
            duong_dan: Thu muc chua hai tep du lieu tho EIA va Gia Vang.

        Tra ve:
            DataFrame gom cac cot chuoi tho theo cau hinh, khong ep kieu hay khu trung.

        Ngoai le:
            LoiCauHinh: Khi cau hinh thieu khoa bat buoc.
            LoiNguonDuLieu: Khi thu muc/tep nguon loi hoac khoa Vang bi trung.
            LoiThieuCot: Khi tep nguon thieu cot bat buoc.
            LoiDuLieuRong: Khi du lieu rong hoac cot trong yeu toan gia tri thieu.
        """
        tep_eia, tep_vang = self._xac_dinh_hai_tep_nguon(duong_dan)
        df_eia = self._bo_nap_eia.nap(tep_eia)
        df_vang = self._bo_nap_vang.nap(tep_vang)

        khoa_eia, khoa_vang = self._cau_hinh.du_lieu["cau_truc_du_lieu"][
            "cot_khoa_hop_nhat"
        ]
        if khoa_eia not in df_eia.columns or khoa_vang not in df_vang.columns:
            raise LoiCauHinh(
                f"Khoa hop nhat '{khoa_eia}' / '{khoa_vang}' khong khop cot nguon."
            )

        try:
            df_hop_nhat = pd.merge(
                df_eia,
                df_vang,
                left_on=khoa_eia,
                right_on=khoa_vang,
                how="left",
                validate="many_to_one",
            )
        except pd.errors.MergeError as loi:
            raise LoiNguonDuLieu(
                f"Nguon Vang co khoa '{khoa_vang}' bi trung, khong the ghep many_to_one.",
                chi_tiet={"nguon": "vang", "khoa": khoa_vang},
            ) from loi

        df_hop_nhat = df_hop_nhat.fillna("")
        so_khong_khop = int((df_hop_nhat[khoa_vang] == "").sum())
        logger.info(
            "Hop nhat tho hoan tat: EIA=%d dong, Vang=%d dong, "
            "dau_ra=%d dong, khong_khop_ngay_vang=%d dong.",
            len(df_eia),
            len(df_vang),
            len(df_hop_nhat),
            so_khong_khop,
        )

        cot_ra = self.cot_dau_ra
        thieu_cot_ra = [cot for cot in cot_ra if cot not in df_hop_nhat.columns]
        if thieu_cot_ra:
            raise LoiCauHinh(
                f"Cot dau ra trong cau hinh khong ton tai sau khi ghep: {thieu_cot_ra}."
            )
        return df_hop_nhat[cot_ra]


def _tao_bo_hop_nhat_tu_cau_hinh(cau_hinh: CauHinh) -> BoHopNhatDuLieu:
    """Khoi tao BoHopNhatDuLieu va hai bo nap con theo thong so tu CauHinh."""
    nhom_nap = cau_hinh.du_lieu.get("nap")
    if not isinstance(nhom_nap, dict):
        raise LoiCauHinh("Thieu nhom 'nap' trong cau hinh.")

    chuoi_thieu = _lay_danh_sach_chuoi(nhom_nap, "gia_tri_thieu_chuoi", "nap")

    eia_cfg = nhom_nap.get("eia")
    vang_cfg = nhom_nap.get("vang")
    if not isinstance(eia_cfg, dict) or not isinstance(vang_cfg, dict):
        raise LoiCauHinh("Thieu nhom con 'nap.eia' hoac 'nap.vang' trong cau hinh.")

    doi_ten_cot = vang_cfg.get("doi_ten_cot")
    if not isinstance(doi_ten_cot, dict):
        raise LoiCauHinh("Khoa 'nap.vang.doi_ten_cot' phai la mot mapping.")

    bo_nap_eia = BoNapEia(
        cot_bat_buoc=_lay_danh_sach_chuoi(eia_cfg, "cot_bat_buoc", "nap.eia"),
        cot_khong_toan_thieu=_lay_danh_sach_chuoi(
            eia_cfg, "cot_khong_toan_thieu", "nap.eia"
        ),
        chuoi_thieu=chuoi_thieu,
    )
    bo_nap_vang = BoNapVang(
        cot_bat_buoc=_lay_danh_sach_chuoi(vang_cfg, "cot_bat_buoc", "nap.vang"),
        cot_khong_toan_thieu=_lay_danh_sach_chuoi(
            vang_cfg, "cot_khong_toan_thieu", "nap.vang"
        ),
        doi_ten_cot=doi_ten_cot,
        chuoi_thieu=chuoi_thieu,
    )
    return BoHopNhatDuLieu(
        bo_nap_eia=bo_nap_eia,
        bo_nap_vang=bo_nap_vang,
        cau_hinh=cau_hinh,
    )


def nap_du_lieu(duong_dan: str | Path) -> pd.DataFrame:
    """Nap va hop nhat du lieu tho EIA va Gia Vang tu thu muc nguon.

    Tham so:
        duong_dan: Duong dan thu muc chua hai tep du lieu tho.

    Tra ve:
        DataFrame gom 14 cot chuoi tho, khong ghi tep ra dia.

    Ngoai le:
        LoiCauHinh: Khi cau hinh thieu nhom 'nap' hoac khoa bat buoc.
        LoiNguonDuLieu: Khi thu muc/tep nguon loi hoac khoa Vang bi trung.
        LoiThieuCot: Khi tep nguon thieu cot bat buoc.
        LoiDuLieuRong: Khi tep nguon rong hoac cot trong yeu toan gia tri thieu.
    """
    cau_hinh = CauHinh()
    bo_hop_nhat = _tao_bo_hop_nhat_tu_cau_hinh(cau_hinh)
    return bo_hop_nhat.hop_nhat(duong_dan)
