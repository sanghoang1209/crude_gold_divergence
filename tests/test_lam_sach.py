"""Bộ kiểm thử đơn vị cho mô-đun lam_sach và cau_hinh của gói dau_vang."""

from pathlib import Path
import sys

import numpy as np
import pandas as pd
import pytest

THU_MUC_GOC = Path(__file__).resolve().parents[1]
DUONG_DAN_SRC = THU_MUC_GOC / "src"
if str(DUONG_DAN_SRC) not in sys.path:
    sys.path.insert(0, str(DUONG_DAN_SRC))

from dau_vang.cau_hinh import CauHinh
from dau_vang.lam_sach import BoLamSach, lam_sach, thong_ke_lam_sach
from dau_vang.lop_co_so import LoiCauHinh, LoiDuLieuRong, LoiThieuCot

TEP_MAU = Path(__file__).resolve().parent / "du_lieu_mau" / "hop_nhat_mau.csv"


def _doc_bang_mau() -> pd.DataFrame:
    """Đọc bảng dữ liệu mẫu ở chế độ chuỗi nguyên bản đúng hợp đồng nap.py."""
    return pd.read_csv(TEP_MAU, dtype=str, keep_default_na=False)


def test_lam_sach_truong_hop_thuong() -> None:
    """Kiểm tra lam_sach xử lý đúng khử trùng, ép kiểu, bù ngày lễ và quy đổi đơn vị."""
    bang_tho = _doc_bang_mau()
    bang_sach = lam_sach(bang_tho)

    assert len(bang_sach) == 8
    assert len(bang_sach.columns) == 13
    assert "period_vang" not in bang_sach.columns
    for cot_phan_tich in (
        "year", "global_regime", "gold_intraday_range_pct", "gold_to_energy_bbl_ratio"
    ):
        assert cot_phan_tich not in bang_sach.columns
    assert str(bang_sach["date"].dtype).startswith("datetime")
    assert str(bang_sach["price_usd_per_bbl"].dtype).startswith("float")
    assert str(bang_sach["gold_close"].dtype).startswith("float")
    assert int(bang_sach["gold_close"].isna().sum()) == 0
    assert int(bang_sach["area_name_clean"].isna().sum()) == 4

    dong_xang = bang_sach.loc[
        (bang_sach["date"] == pd.Timestamp("2008-09-15"))
        & (bang_sach["series"] == "EER_EPMRU_PF4_RGC_DPG")
    ].iloc[0]
    assert dong_xang["price_usd_per_bbl"] == pytest.approx(105.0)

    dong_ngay_le = bang_sach.loc[
        (bang_sach["date"] == pd.Timestamp("2020-04-20"))
        & (bang_sach["series"] == "RBRTE")
    ].iloc[0]
    assert dong_ngay_le["gold_close"] == pytest.approx(1700.0)
    assert dong_ngay_le["price_usd_per_bbl"] == pytest.approx(20.0)

    dong_2025 = bang_sach.loc[bang_sach["date"] == pd.Timestamp("2025-05-01")].iloc[0]
    assert dong_2025["price_usd_per_bbl"] == pytest.approx(126.0)
    assert dong_2025["gold_close"] == pytest.approx(3240.0)


def test_lam_sach_khong_sua_bang_dau_vao_va_lap_lai_bang_nhau() -> None:
    """Kiểm tra lam_sach không sửa df gốc và trả về kết quả bằng nhau khi gọi hai lần."""
    bang_tho = _doc_bang_mau()
    ban_chup_goc = bang_tho.copy(deep=True)

    lan_mot = lam_sach(bang_tho)
    lan_hai = lam_sach(bang_tho)

    assert bang_tho.equals(ban_chup_goc)
    assert lan_mot.equals(lan_hai)


def test_lam_sach_bang_rong() -> None:
    """Kiểm tra lam_sach phát LoiDuLieuRong khi nhận DataFrame rỗng."""
    bang_rong = _doc_bang_mau().iloc[0:0].copy()
    with pytest.raises(LoiDuLieuRong):
        lam_sach(bang_rong)


def test_lam_sach_thieu_cot_bat_buoc() -> None:
    """Kiểm tra lam_sach phát LoiThieuCot khi thiếu cột bắt buộc."""
    bang_thieu = _doc_bang_mau().drop(columns=["gold_close", "units"])
    with pytest.raises(LoiThieuCot):
        lam_sach(bang_thieu)


def test_lam_sach_cot_toan_gia_tri_thieu() -> None:
    """Kiểm tra lam_sach phát LoiDuLieuRong khi một cột trọng yếu toàn giá trị thiếu."""
    bang_toan_thieu = _doc_bang_mau()
    bang_toan_thieu["value"] = "NA"
    with pytest.raises(LoiDuLieuRong):
        lam_sach(bang_toan_thieu)


def test_thong_ke_lam_sach_bat_bien_tinh_tay() -> None:
    """Kiểm tra thong_ke_lam_sach khớp chính xác với giá trị tính tay trên tệp mẫu."""
    bang_tho = _doc_bang_mau()
    bang_sach = lam_sach(bang_tho)
    ket_qua = thong_ke_lam_sach(bang_tho, bang_sach)

    ky_vong = {
        "gia_tri_thieu": 8,
        "ban_ghi_trung": 2,
        "kieu_sai": 44,
        "danh_muc_chuan_hoa": 4,
    }
    assert set(ket_qua.keys()) == set(ky_vong.keys())
    assert all(isinstance(v, int) for v in ket_qua.values())
    assert ket_qua == ky_vong


def test_thong_ke_lam_sach_bang_sau_rong() -> None:
    """Kiểm tra thong_ke_lam_sach phát LoiDuLieuRong khi bảng sau rỗng."""
    bang_tho = _doc_bang_mau()
    bang_sau_rong = pd.DataFrame()
    with pytest.raises(LoiDuLieuRong):
        thong_ke_lam_sach(bang_tho, bang_sau_rong)


def test_bo_lam_sach_phuong_thuc_tinh_va_thuoc_tinh() -> None:
    """Kiểm tra @staticmethod quy_doi_sang_thung, @property và __repr__ của BoLamSach."""
    bo_lam_sach = BoLamSach()
    assert bo_lam_sach.he_so_gal_sang_bbl == pytest.approx(42.0)
    assert "BoLamSach(" in repr(bo_lam_sach)

    gia_quy_doi = BoLamSach.quy_doi_sang_thung(
        gia=np.array([2.0, 80.0, 1.5]),
        don_vi=np.array([" $/gal ", "$/BBL", "$/Gal"]),
        don_vi_gallon="$/GAL",
        he_so=42.0,
    )
    assert np.allclose(gia_quy_doi, np.array([84.0, 80.0, 63.0]))


def test_cau_hinh_doc_va_ca_bien_sai(tmp_path: Path) -> None:
    """Kiểm tra CauHinh.tu_tep đọc đúng cau_hinh.yaml và phát LoiCauHinh khi sai."""
    cau_hinh = CauHinh.tu_tep(THU_MUC_GOC / "cau_hinh.yaml")
    assert cau_hinh.seed == 20261
    assert cau_hinh.he_so_gal_sang_bbl == pytest.approx(42.0)
    assert "CauHinh(" in repr(cau_hinh)

    with pytest.raises(LoiCauHinh):
        CauHinh.tu_tep(tmp_path / "khong_ton_tai.yaml")

    tep_sai = tmp_path / "sai_duong_dan.yaml"
    tep_sai.write_text(
        "du_an:\n  seed: 1\nduong_dan:\n  du_lieu_sach: '/abs/path.csv'\n"
        "cot_bat_buoc:\n  eia: []\n  vang: []\n  hop_nhat: ['a']\n"
        "lam_sach:\n  gia_tri_thieu_chuoi: ['']\n  khoa_trung: ['a']\n"
        "  cot_khong_duoc_toan_thieu: ['a']\n  cot_gia_vang: ['b']\n"
        "  cot_loai_bo: []\n  don_vi_gallon: '$/GAL'\n  don_vi_thung: '$/BBL'\n"
        "  he_so_gal_sang_bbl: 42.0\n"
        "phan_tich: {}\nbieu_do: {}\n",
        encoding="utf-8",
    )
    with pytest.raises(LoiCauHinh):
        CauHinh.tu_tep(tep_sai)
