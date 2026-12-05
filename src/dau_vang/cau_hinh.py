"""Doc va kiem tra cau hinh YAML cua du an."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

import yaml

from .lop_co_so import LoiCauHinh


logger = logging.getLogger(__name__)


class CauHinh:
    """Doc cau hinh YAML va kiem tra cac duong dan duoc khai bao.

    Tham so:
        duong_dan_tep: Duong dan toi tep YAML. Neu bo trong, dung
            ``cau_hinh.yaml`` o thu muc goc du an.

    Tra ve:
        Doi tuong ``CauHinh`` da doc va kiem tra thanh cong.

    Ngoai le:
        LoiCauHinh: Tep khong ton tai, YAML khong hop le hoac cau truc/
            duong dan trong tep khong dung quy uoc.
    """

    _NHOM_DUONG_DAN = {
        "du_lieu": {"thu_muc_goc", "tho", "ngoai", "trung_gian", "da_xu_ly"},
        "tep": {
            "eia_tho",
            "vang_tho",
            "hop_nhat_tho",
            "du_lieu_sach",
            "tom_tat",
            "nhat_ky",
        },
        "ket_qua": {"thu_muc_goc", "bang", "hinh"},
    }

    def __init__(self, duong_dan_tep: str | Path | None = None) -> None:
        """Nap YAML va xac nhan cac khai bao duong dan.

        Tham so:
            duong_dan_tep: Tep YAML can doc; mac dinh la tep cau hinh cua du an.

        Tra ve:
            Khong co. Doi tuong duoc khoi tao voi ``du_lieu`` va ``tep``.

        Ngoai le:
            LoiCauHinh: Neu tep khong doc duoc hoac noi dung khong hop le.
        """
        self.goc_du_an = Path(__file__).resolve().parents[2]
        duong_dan = Path(duong_dan_tep) if duong_dan_tep is not None else Path(
            "cau_hinh.yaml"
        )
        if not duong_dan.is_absolute():
            duong_dan = self.goc_du_an / duong_dan
        self.tep = duong_dan.resolve()

        self.du_lieu = self._doc_yaml(self.tep)
        self.kiem_tra_cau_truc_duong_dan()
        logger.info("Da doc va kiem tra cau hinh tu %s", self.tep)

    @staticmethod
    def _doc_yaml(duong_dan: Path) -> dict[str, Any]:
        """Doc tep YAML an toan va yeu cau noi dung goc la mapping.

        Tham so:
            duong_dan: Duong dan tep YAML.

        Tra ve:
            Mapping cau hinh duoc doc tu tep.

        Ngoai le:
            LoiCauHinh: Tep khong ton tai, khong doc duoc, sai cu phap YAML,
                hoac noi dung goc khong phai mapping.
        """
        try:
            with duong_dan.open("r", encoding="utf-8") as tep:
                du_lieu = yaml.safe_load(tep)
        except FileNotFoundError as loi:
            raise LoiCauHinh(f"Khong tim thay tep cau hinh: {duong_dan}") from loi
        except (OSError, yaml.YAMLError) as loi:
            raise LoiCauHinh(f"Khong doc duoc YAML tai {duong_dan}: {loi}") from loi

        if not isinstance(du_lieu, dict):
            raise LoiCauHinh("Noi dung YAML phai la mot mapping o cap cao nhat.")
        return du_lieu

    def kiem_tra_cau_truc_duong_dan(self) -> None:
        """Kiem tra du cac nhom, khoa va gia tri duong dan bat buoc.

        Tham so:
            Khong co.

        Tra ve:
            Khong co. Phuong thuc ket thuc neu khai bao hop le.

        Ngoai le:
            LoiCauHinh: Thieu nhom/khoa bat buoc hoac duong dan rong, tuyet doi,
                hay co thanh phan ``..``.
        """
        nhom_duong_dan = self.du_lieu.get("duong_dan")
        if not isinstance(nhom_duong_dan, dict):
            raise LoiCauHinh("Thieu nhom 'duong_dan' hoac gia tri khong phai mapping.")

        for ten_nhom, cac_khoa_bat_buoc in self._NHOM_DUONG_DAN.items():
            nhom = nhom_duong_dan.get(ten_nhom)
            if not isinstance(nhom, dict):
                raise LoiCauHinh(
                    f"Thieu nhom duong dan '{ten_nhom}' hoac gia tri khong phai mapping."
                )
            thieu = cac_khoa_bat_buoc.difference(nhom)
            if thieu:
                danh_sach = ", ".join(sorted(thieu))
                raise LoiCauHinh(f"Nhom '{ten_nhom}' thieu cac khoa: {danh_sach}.")

            for khoa in cac_khoa_bat_buoc:
                gia_tri = nhom[khoa]
                if not isinstance(gia_tri, str) or not gia_tri.strip():
                    raise LoiCauHinh(
                        f"Duong dan 'duong_dan.{ten_nhom}.{khoa}' phai la chuoi khong rong."
                    )
                duong_dan = Path(gia_tri)
                if duong_dan.is_absolute() or duong_dan.drive:
                    raise LoiCauHinh(
                        f"Duong dan '{gia_tri}' phai la duong dan tuong doi."
                    )
                if ".." in duong_dan.parts:
                    raise LoiCauHinh(
                        f"Duong dan '{gia_tri}' khong duoc thoat khoi thu muc du an."
                    )

    def lay_duong_dan(self, nhom: str, khoa: str) -> Path:
        """Tra ve duong dan da phan giai tu thu muc goc du an.

        Tham so:
            nhom: Ten nhom, vi du ``"tep"`` hoac ``"du_lieu"``.
            khoa: Ten duong dan trong nhom.

        Tra ve:
            Duong dan ``Path`` tuyet doi da tao tu duong dan tuong doi trong YAML.

        Ngoai le:
            LoiCauHinh: Nhom hoac khoa khong ton tai trong cau hinh.
        """
        try:
            gia_tri = self.du_lieu["duong_dan"][nhom][khoa]
        except (KeyError, TypeError) as loi:
            raise LoiCauHinh(
                f"Khong co duong dan 'duong_dan.{nhom}.{khoa}' trong cau hinh."
            ) from loi
        return (self.goc_du_an / gia_tri).resolve()
