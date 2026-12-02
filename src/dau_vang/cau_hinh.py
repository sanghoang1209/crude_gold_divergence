"""Đọc và kiểm tra tính hợp lệ của tệp cấu hình YAML cho phần làm sạch dau_vang."""

from pathlib import Path

import yaml

from .lop_co_so import LoiCauHinh

KHOA_CAP_NGOAI = (
    "du_an",
    "duong_dan",
    "cot_bat_buoc",
    "lam_sach",
)

KHOA_LAM_SACH = (
    "gia_tri_thieu_chuoi",
    "khoa_trung",
    "cot_khong_duoc_toan_thieu",
    "cot_gia_vang",
    "cot_loai_bo",
    "don_vi_gallon",
    "don_vi_thung",
    "he_so_gal_sang_bbl",
)

DUONG_DAN_MAC_DINH = Path("cau_hinh.yaml")


class CauHinh:
    """Lưu trữ và cung cấp truy cập chỉ đọc tới các tham số cấu hình làm sạch."""

    def __init__(self, du_lieu: dict[str, object], nguon: str | Path = "<bo_nho>") -> None:
        """Khởi tạo và kiểm tra tính hợp lệ của từ điển cấu hình."""
        self._nguon = Path(nguon)
        self._kiem_tra_tong_the(du_lieu)
        self._du_lieu = du_lieu

    @staticmethod
    def _tim_tep(duong_dan: str | Path | None) -> tuple[Path, Path]:
        """Xác định đường dẫn tệp YAML cần đọc và tên hiển thị tương đối."""
        if duong_dan is not None:
            tep = Path(duong_dan)
            return tep, tep
        if DUONG_DAN_MAC_DINH.is_file():
            return DUONG_DAN_MAC_DINH, DUONG_DAN_MAC_DINH
        tep_goc = Path(__file__).resolve().parents[2] / DUONG_DAN_MAC_DINH
        return tep_goc, DUONG_DAN_MAC_DINH

    @classmethod
    def tu_tep(cls, duong_dan: str | Path | None = None) -> "CauHinh":
        """Đọc tệp YAML và tạo đối tượng CauHinh đã được kiểm tra hợp lệ."""
        tep, ten_nguon = cls._tim_tep(duong_dan)
        if not tep.is_file():
            raise LoiCauHinh(f"Khong tim thay tep cau hinh: '{tep}'.")
        try:
            noi_dung = yaml.safe_load(tep.read_text(encoding="utf-8"))
        except yaml.YAMLError as err:
            raise LoiCauHinh(f"Loi cu phap YAML trong tep '{tep}': {err}")
        if not isinstance(noi_dung, dict):
            raise LoiCauHinh(f"Tep cau hinh '{tep}' phai chua mot doi tuong dang dict.")
        return cls(noi_dung, nguon=ten_nguon)

    def _kiem_tra_tong_the(self, du_lieu: dict[str, object]) -> None:
        """Kiểm tra đủ khóa cấp ngoài, đường dẫn tương đối và tham số làm sạch."""
        if not isinstance(du_lieu, dict):
            raise LoiCauHinh(f"Cau hinh '{self._nguon}' phai la kieu dict.")
        thieu = [k for k in KHOA_CAP_NGOAI if k not in du_lieu]
        if thieu:
            raise LoiCauHinh(f"Tep '{self._nguon}' thieu nhom: {', '.join(thieu)}.")
        for nhom in KHOA_CAP_NGOAI:
            if not isinstance(du_lieu[nhom], dict):
                raise LoiCauHinh(f"Nhom '{nhom}' trong '{self._nguon}' phai la kieu dict.")
        self._kiem_tra_duong_dan(du_lieu["duong_dan"])
        self._kiem_tra_cot_va_lam_sach(du_lieu)
        self._kiem_tra_tham_so_so(du_lieu)

    def _kiem_tra_duong_dan(self, ds_duong_dan: dict[str, object]) -> None:
        """Kiểm tra mỗi đường dẫn trong cấu hình là chuỗi tương đối hợp lệ."""
        if not ds_duong_dan:
            raise LoiCauHinh(f"Muc 'duong_dan' trong '{self._nguon}' khong duoc rong.")
        for khoa, gia_tri in ds_duong_dan.items():
            if not isinstance(gia_tri, str) or not gia_tri.strip():
                raise LoiCauHinh(f"Khoa 'duong_dan.{khoa}' khong duoc rong.")
            if Path(gia_tri).is_absolute():
                raise LoiCauHinh(f"Khoa 'duong_dan.{khoa}' phai la duong dan tuong doi.")

    def _kiem_tra_cot_va_lam_sach(self, du_lieu: dict[str, object]) -> None:
        """Kiểm tra cột bắt buộc của bảng hợp nhất và các khóa nhóm lam_sach."""
        hop_nhat = du_lieu["cot_bat_buoc"].get("hop_nhat")
        if not isinstance(hop_nhat, list) or not hop_nhat:
            raise LoiCauHinh("Khoa 'cot_bat_buoc.hop_nhat' phai la list khong rong.")
        thieu_ls = [k for k in KHOA_LAM_SACH if k not in du_lieu["lam_sach"]]
        if thieu_ls:
            raise LoiCauHinh(f"Nhom 'lam_sach' thieu khoa: {', '.join(thieu_ls)}.")

    def _kiem_tra_tham_so_so(self, du_lieu: dict[str, object]) -> None:
        """Kiểm tra kiểu và miền giá trị của seed và hệ số quy đổi đơn vị."""
        seed = du_lieu["du_an"].get("seed")
        if isinstance(seed, bool) or not isinstance(seed, int):
            raise LoiCauHinh("Khoa 'du_an.seed' phai la so nguyen.")
        he_so = du_lieu["lam_sach"].get("he_so_gal_sang_bbl")
        if isinstance(he_so, bool) or not isinstance(he_so, (int, float)) or he_so <= 0:
            raise LoiCauHinh("Khoa 'lam_sach.he_so_gal_sang_bbl' phai la so duong.")

    @property
    def seed(self) -> int:
        """Trả về giá trị seed cố định của dự án."""
        return int(self._du_lieu["du_an"]["seed"])

    @property
    def duong_dan(self) -> dict[str, Path]:
        """Trả về từ điển đường dẫn tương đối dạng Path."""
        return {k: Path(v) for k, v in self._du_lieu["duong_dan"].items()}

    @property
    def cot_bat_buoc(self) -> dict[str, tuple[str, ...]]:
        """Trả về danh sách cột bắt buộc đã khai báo trong cấu hình."""
        return {k: tuple(v) for k, v in self._du_lieu["cot_bat_buoc"].items()}

    @property
    def gia_tri_thieu_chuoi(self) -> tuple[str, ...]:
        """Trả về các chuỗi được xem là giá trị thiếu cần chuẩn hóa."""
        return tuple(self._du_lieu["lam_sach"]["gia_tri_thieu_chuoi"])

    @property
    def khoa_trung(self) -> tuple[str, ...]:
        """Trả về các cột dùng làm khóa khử bản ghi trùng."""
        return tuple(self._du_lieu["lam_sach"]["khoa_trung"])

    @property
    def cot_khong_duoc_toan_thieu(self) -> tuple[str, ...]:
        """Trả về các cột trọng yếu không được phép toàn giá trị thiếu."""
        return tuple(self._du_lieu["lam_sach"]["cot_khong_duoc_toan_thieu"])

    @property
    def cot_gia_vang(self) -> tuple[str, ...]:
        """Trả về danh sách các cột giá vàng cần ép kiểu và bù ngày lễ."""
        return tuple(self._du_lieu["lam_sach"]["cot_gia_vang"])

    @property
    def cot_loai_bo(self) -> tuple[str, ...]:
        """Trả về danh sách cột dư thừa cần loại bỏ (ví dụ: lịch Jalali)."""
        return tuple(self._du_lieu["lam_sach"]["cot_loai_bo"])

    @property
    def don_vi_gallon(self) -> str:
        """Trả về ký hiệu đơn vị tính theo gallon cần quy đổi."""
        return str(self._du_lieu["lam_sach"]["don_vi_gallon"])

    @property
    def don_vi_thung(self) -> str:
        """Trả về ký hiệu đơn vị chuẩn tính theo thùng."""
        return str(self._du_lieu["lam_sach"]["don_vi_thung"])

    @property
    def he_so_gal_sang_bbl(self) -> float:
        """Trả về hệ số quy đổi từ gallon sang thùng (42.0)."""
        return float(self._du_lieu["lam_sach"]["he_so_gal_sang_bbl"])

    def __repr__(self) -> str:
        """Trả về chuỗi mô tả đối tượng CauHinh."""
        return f"{type(self).__name__}(nguon={str(self._nguon)!r}, seed={self.seed})"
