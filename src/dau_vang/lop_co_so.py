"""He ngoai le rieng va lop truu tuong nen cho khau nap du lieu."""

from __future__ import annotations

from abc import ABC, abstractmethod
import logging
from pathlib import Path
from typing import Any

import pandas as pd

logger = logging.getLogger(__name__)


class LoiDuAn(Exception):
    """Ngoai le goc cua du an dau - vang."""

    def __init__(self, thong_diep: str, chi_tiet: dict[str, Any] | None = None) -> None:
        """Khoi tao ngoai le du an kem thong tin chi tiet tuy chon.

        Tham so:
            thong_diep: Thong diep mo ta loi.
            chi_tiet: Tu dien thong tin bo sung (tep, cot, nguon).

        Tra ve:
            Khong tra ve.

        Ngoai le:
            Khong phat sinh.
        """
        super().__init__(thong_diep)
        self.thong_diep = thong_diep
        self.chi_tiet: dict[str, Any] = chi_tiet or {}

    def __repr__(self) -> str:
        """Tra ve chuoi bieu dien doi tuong ngoai le.

        Tham so:
            Khong co.

        Tra ve:
            Chuoi mo ta ten lop va thong diep loi.

        Ngoai le:
            Khong phat sinh.
        """
        return f"{self.__class__.__name__}(thong_diep={self.thong_diep!r})"


class LoiCauHinh(LoiDuAn):
    """Ngoai le khi tep hoac tham so cau hinh khong hop le."""


class LoiNguonDuLieu(LoiDuAn):
    """Ngoai le khi doc hoac ket noi nguon du lieu that bai."""


class LoiThieuCot(LoiDuAn):
    """Ngoai le khi du lieu thieu mot hoac nhieu cot bat buoc."""


class LoiDuLieuRong(LoiDuAn):
    """Ngoai le khi tap du lieu rong hoac khong co ban ghi hop le."""


class BoTheoDoiNap:
    """Lop ho tro theo doi so lan nap va trang thai gan nhat (quan he chua)."""

    def __init__(self, ten_trinh_theo_doi: str = "mac_dinh") -> None:
        """Khoi tao bo theo doi qua trinh nap du lieu.

        Tham so:
            ten_trinh_theo_doi: Ten dinh danh cua bo theo doi.

        Tra ve:
            Khong tra ve.

        Ngoai le:
            Khong phat sinh.
        """
        self.ten_trinh_theo_doi = ten_trinh_theo_doi
        self._so_lan_nap: int = 0
        self._so_dong_gan_nhat: int = 0

    @property
    def so_lan_nap(self) -> int:
        """Tra ve tong so lan nap du lieu da thuc hien.

        Tham so:
            Khong co.

        Tra ve:
            So nguyen chi so lan nap.

        Ngoai le:
            Khong phat sinh.
        """
        return self._so_lan_nap

    def ghi_nhan(self, so_dong: int) -> None:
        """Cap nhat bo dem sau moi lan nap thanh cong.

        Tham so:
            so_dong: So dong cua bang du lieu vua nap.

        Tra ve:
            Khong tra ve.

        Ngoai le:
            LoiDuLieuRong: Khi so dong nap nho hon hoac bang 0.
        """
        if so_dong <= 0:
            raise LoiDuLieuRong(
                "Du lieu nap vao khong co dong nao.",
                chi_tiet={"so_dong": so_dong, "trinh_theo_doi": self.ten_trinh_theo_doi},
            )
        self._so_lan_nap += 1
        self._so_dong_gan_nhat = so_dong

    def __len__(self) -> int:
        """Tra ve so dong cua lan nap gan nhat.

        Tham so:
            Khong co.

        Tra ve:
            So dong gan nhat.

        Ngoai le:
            Khong phat sinh.
        """
        return self._so_dong_gan_nhat

    def __repr__(self) -> str:
        """Tra ve chuoi bieu dien trang thai bo theo doi.

        Tham so:
            Khong co.

        Tra ve:
            Chuoi mo ta bo theo doi.

        Ngoai le:
            Khong phat sinh.
        """
        return (
            f"BoTheoDoiNap(ten={self.ten_trinh_theo_doi!r}, "
            f"so_lan_nap={self._so_lan_nap}, so_dong_gan_nhat={self._so_dong_gan_nhat})"
        )


class BoNapDuLieu(ABC):
    """Lop truu tuong nen cho cac bo nap du lieu theo tung nguon."""

    def __init__(
        self,
        ten_nguon: str,
        cot_bat_buoc: list[str] | None = None,
        bo_theo_doi: BoTheoDoiNap | None = None,
    ) -> None:
        """Khoi tao bo nap du lieu truu tuong.

        Tham so:
            ten_nguon: Ten nhan dien nguon du lieu.
            cot_bat_buoc: Danh sach ten cot bat buoc phai co trong bang du lieu.
            bo_theo_doi: Doi tuong BoTheoDoiNap duoc chua ben trong bo nap.

        Tra ve:
            Khong tra ve.

        Ngoai le:
            LoiCauHinh: Khi ten_nguon rong.
        """
        if not ten_nguon or not ten_nguon.strip():
            raise LoiCauHinh("Ten nguon du lieu khong duoc de trong.")
        self.ten_nguon = ten_nguon.strip()
        self._cot_bat_buoc: list[str] = list(cot_bat_buoc) if cot_bat_buoc else []
        self._bo_theo_doi: BoTheoDoiNap = bo_theo_doi or BoTheoDoiNap(f"theo_doi_{self.ten_nguon}")
        self._du_lieu_gan_nhat: pd.DataFrame | None = None

    @property
    def cot_bat_buoc(self) -> list[str]:
        """Tra ve ban sao danh sach cot bat buoc.

        Tham so:
            Khong co.

        Tra ve:
            Danh sach ten cot bat buoc.

        Ngoai le:
            Khong phat sinh.
        """
        return list(self._cot_bat_buoc)

    @staticmethod
    def chuan_hoa_duong_dan(duong_dan: str | Path) -> Path:
        """Chuyen duong dan dau vao sang doi tuong Path.

        Tham so:
            duong_dan: Duong dan dang chuoi hoac Path.

        Tra ve:
            Doi tuong Path tuong ung.

        Ngoai le:
            LoiCauHinh: Khi duong dan rong.
        """
        if str(duong_dan).strip() == "":
            raise LoiCauHinh("Duong dan du lieu khong duoc rong.")
        return Path(duong_dan)

    @classmethod
    def tu_danh_sach_cot(cls, ten_nguon: str, *cot: str) -> "BoNapDuLieu":
        """Phuong thuc lop ho tro tao nhanh tham so cot bat buoc cho lop con.

        Tham so:
            ten_nguon: Ten nhan dien nguon du lieu.
            cot: Cac ten cot bat buoc.

        Tra ve:
            Khong the khoi tao truc tiep lop truu tuong; lop con se ke thua.

        Ngoai le:
            TypeError: Khi lop truu tuong chua cai dat du phuong thuc truu tuong.
        """
        return cls(ten_nguon=ten_nguon, cot_bat_buoc=list(cot))  # type: ignore[abstract]

    def kiem_tra_bang(self, df: pd.DataFrame, duong_dan: str | Path = "") -> pd.DataFrame:
        """Kiem tra du lieu khong rong va du cac cot bat buoc.

        Tham so:
            df: Bang du lieu can kiem tra.
            duong_dan: Duong dan nguon de ghi log va chi tiet loi.

        Tra ve:
            Bang du lieu da qua kiem tra.

        Ngoai le:
            LoiDuLieuRong: Khi bang du lieu rong.
            LoiThieuCot: Khi thieu mot hoac nhieu cot bat buoc.
        """
        if df is None or df.empty:
            raise LoiDuLieuRong(
                f"Nguon '{self.ten_nguon}' tra ve bang du lieu rong.",
                chi_tiet={"nguon": self.ten_nguon, "duong_dan": str(duong_dan)},
            )

        cot_thieu = [cot for cot in self._cot_bat_buoc if cot not in df.columns]
        if cot_thieu:
            raise LoiThieuCot(
                f"Nguon '{self.ten_nguon}' thieu cot bat buoc: {cot_thieu}.",
                chi_tiet={
                    "nguon": self.ten_nguon,
                    "duong_dan": str(duong_dan),
                    "cot_thieu": cot_thieu,
                },
            )

        self._bo_theo_doi.ghi_nhan(len(df))
        self._du_lieu_gan_nhat = df
        logger.info(
            "Nap thanh cong nguon '%s' tu '%s' voi %d dong.",
            self.ten_nguon,
            str(duong_dan),
            len(df),
        )
        return df

    @abstractmethod
    def nap(self, duong_dan: str | Path) -> pd.DataFrame:
        """Nap du lieu tu nguon chi dinh va tra ve DataFrame.

        Tham so:
            duong_dan: Duong dan tep hoac diem du lieu dau vao.

        Tra ve:
            Bang du lieu dang pandas DataFrame.

        Ngoai le:
            LoiNguonDuLieu: Khi khong doc duoc du lieu tu nguon.
            LoiThieuCot: Khi thieu cot bat buoc.
            LoiDuLieuRong: Khi du lieu rong.
        """

    def __len__(self) -> int:
        """Tra ve so dong cua bang du lieu nap gan nhat.

        Tham so:
            Khong co.

        Tra ve:
            So dong cua du lieu gan nhat (0 neu chua nap).

        Ngoai le:
            Khong phat sinh.
        """
        if self._du_lieu_gan_nhat is None:
            return 0
        return len(self._du_lieu_gan_nhat)

    def __repr__(self) -> str:
        """Tra ve chuoi bieu dien bo nap du lieu.

        Tham so:
            Khong co.

        Tra ve:
            Chuoi mo ta ten lop, ten nguon va so dong gan nhat.

        Ngoai le:
            Khong phat sinh.
        """
        return (
            f"{self.__class__.__name__}("
            f"ten_nguon={self.ten_nguon!r}, so_dong={len(self)})"
        )
