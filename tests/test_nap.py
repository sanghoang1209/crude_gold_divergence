"""Kiem thu don vi cho mo-dun nap du lieu."""

from __future__ import annotations

from pathlib import Path
import shutil

import pandas as pd
import pytest

from dau_vang import nap_du_lieu
from dau_vang.cau_hinh import CauHinh
from dau_vang.lop_co_so import (
    LoiCauHinh,
    LoiDuLieuRong,
    LoiNguonDuLieu,
    LoiThieuCot,
)
from dau_vang.nap import (
    BoHopNhatDuLieu,
    BoNapEia,
    BoNapVang,
)

THU_MUC_MAU = Path("tests/du_lieu_mau")
YAML_MAU = THU_MUC_MAU / "cau_hinh_nap_mau.yaml"


def _tao_thu_muc_mau_tam(tmp_path: Path) -> Path:
    """Sao chep hai tep mau chuan vao thu muc tam de thay doi cho ca bien."""
    thu_muc = tmp_path / "raw_mau"
    thu_muc.mkdir(parents=True, exist_ok=True)
    shutil.copy2(
        THU_MUC_MAU / "eia_petroleum_spot_raw.csv",
        thu_muc / "eia_petroleum_spot_raw.csv",
    )
    shutil.copy2(
        THU_MUC_MAU / "hf_gold_daily_raw.csv",
        thu_muc / "hf_gold_daily_raw.csv",
    )
    return thu_muc


def _tao_bo_nap_eia_mau(cau_hinh: CauHinh) -> BoNapEia:
    """Khoi tao BoNapEia tu tep cau hinh mau."""
    nap_cfg = cau_hinh.du_lieu["nap"]
    eia_cfg = nap_cfg["eia"]
    return BoNapEia(
        cot_bat_buoc=eia_cfg["cot_bat_buoc"],
        cot_khong_toan_thieu=eia_cfg["cot_khong_toan_thieu"],
        chuoi_thieu=nap_cfg["gia_tri_thieu_chuoi"],
    )


def _tao_bo_nap_vang_mau(cau_hinh: CauHinh) -> BoNapVang:
    """Khoi tao BoNapVang tu tep cau hinh mau."""
    nap_cfg = cau_hinh.du_lieu["nap"]
    vang_cfg = nap_cfg["vang"]
    return BoNapVang(
        cot_bat_buoc=vang_cfg["cot_bat_buoc"],
        cot_khong_toan_thieu=vang_cfg["cot_khong_toan_thieu"],
        doi_ten_cot=vang_cfg["doi_ten_cot"],
        chuoi_thieu=nap_cfg["gia_tri_thieu_chuoi"],
    )


@pytest.fixture()
def dung_yaml_mau(monkeypatch: pytest.MonkeyPatch) -> CauHinh:
    """Chuyen huong CauHinh() trong nap.py sang YAML mau trong tests/du_lieu_mau."""
    cau_hinh = CauHinh(YAML_MAU)
    monkeypatch.setattr("dau_vang.nap.CauHinh", lambda: CauHinh(YAML_MAU))
    return cau_hinh


def test_nap_du_lieu_truong_hop_thuong(dung_yaml_mau: CauHinh) -> None:
    """Kiem tra nap_du_lieu tra ve 14 cot chuoi tho, giu NA va khong khu trung."""
    df = nap_du_lieu(THU_MUC_MAU)

    assert list(df.columns) == dung_yaml_mau.du_lieu["nap"]["cot_dau_ra"]
    assert len(df.columns) == 14
    assert len(df) == 6
    for cot in df.columns:
        assert pd.api.types.is_string_dtype(df[cot])

    assert (df["area-name"] == "NA").sum() == 4
    assert df.loc[0, "period_vang"] == "1387-06-25"
    assert df.loc[3, "units"] == "$/GAL"
    assert df.loc[3, "value"] == "2.50"


def test_nap_du_lieu_ngay_khong_khop(dung_yaml_mau: CauHinh) -> None:
    """Kiem tra ngay EIA khong co ben Vang van duoc giu lai qua left join."""
    df = nap_du_lieu(THU_MUC_MAU)

    dong_khong_khop = df[df["period"] == "2020-04-20"]
    assert len(dong_khong_khop) == 1
    assert dong_khong_khop["date_greg"].iloc[0] == ""
    assert dong_khong_khop["gold_close"].iloc[0] == ""


def test_nap_du_lieu_bang_rong(
    dung_yaml_mau: CauHinh,
    tmp_path: Path,
) -> None:
    """Kiem tra phat LoiDuLieuRong khi mot trong hai tep dau vao rong."""
    thu_muc = _tao_thu_muc_mau_tam(tmp_path)
    (thu_muc / "eia_petroleum_spot_raw.csv").write_text("", encoding="utf-8")

    with pytest.raises(LoiDuLieuRong):
        nap_du_lieu(thu_muc)


def test_nap_du_lieu_thieu_cot(
    dung_yaml_mau: CauHinh,
    tmp_path: Path,
) -> None:
    """Kiem tra phat LoiThieuCot khi tep thieu mot cot bat buoc."""
    thu_muc = _tao_thu_muc_mau_tam(tmp_path)
    (thu_muc / "hf_gold_daily_raw.csv").write_text(
        "date_greg,period,open,high,low\n2008-09-15,1387-06-25,770,790,765\n",
        encoding="utf-8",
    )

    with pytest.raises(LoiThieuCot):
        nap_du_lieu(thu_muc)


def test_nap_du_lieu_cot_toan_gia_tri_thieu(
    dung_yaml_mau: CauHinh,
    tmp_path: Path,
) -> None:
    """Kiem tra phat LoiDuLieuRong khi cot trong yeu toan gia tri thieu."""
    thu_muc = _tao_thu_muc_mau_tam(tmp_path)
    (thu_muc / "hf_gold_daily_raw.csv").write_text(
        "date_greg,period,open,high,low,close\n"
        "2008-09-15,1387-06-25,770,790,765,NA\n"
        "2020-04-17,1399-01-29,1700,1717,1683,\n",
        encoding="utf-8",
    )

    with pytest.raises(LoiDuLieuRong):
        nap_du_lieu(thu_muc)


def test_nap_du_lieu_thieu_khoa_nap_cau_hinh() -> None:
    """Kiem tra phat LoiCauHinh khi cau_hinh.yaml thieu nhom 'nap'."""
    with pytest.raises(LoiCauHinh):
        nap_du_lieu(THU_MUC_MAU)


def test_nap_eia_tep_khong_ton_tai(tmp_path: Path) -> None:
    """Kiem tra BoNapEia phat LoiNguonDuLieu khi tep khong ton tai."""
    cau_hinh = CauHinh(YAML_MAU)
    bo_nap = _tao_bo_nap_eia_mau(cau_hinh)
    with pytest.raises(LoiNguonDuLieu):
        bo_nap.nap(tmp_path / "khong_ton_tai.csv")


def test_bo_hop_nhat_thieu_khoa_cau_hinh() -> None:
    """Kiem tra BoHopNhatDuLieu phat LoiCauHinh khi thieu khoa cau_truc_du_lieu."""
    cau_hinh = CauHinh(YAML_MAU)
    bo_eia = _tao_bo_nap_eia_mau(cau_hinh)
    bo_vang = _tao_bo_nap_vang_mau(cau_hinh)
    cau_hinh.du_lieu.pop("cau_truc_du_lieu", None)

    with pytest.raises(LoiCauHinh):
        BoHopNhatDuLieu(bo_eia, bo_vang, cau_hinh=cau_hinh)


def test_bo_hop_nhat_khoa_vang_trung(
    dung_yaml_mau: CauHinh,
    tmp_path: Path,
) -> None:
    """Kiem tra phat LoiNguonDuLieu khi nguon Vang trung khoa (validate many_to_one)."""
    thu_muc = _tao_thu_muc_mau_tam(tmp_path)
    (thu_muc / "hf_gold_daily_raw.csv").write_text(
        "date_greg,period,open,high,low,close\n"
        "2008-09-15,1387-06-25,770.0,790.0,765.0,785.0\n"
        "2008-09-15,1387-06-25,771.0,791.0,766.0,786.0\n",
        encoding="utf-8",
    )

    with pytest.raises(LoiNguonDuLieu):
        nap_du_lieu(thu_muc)
