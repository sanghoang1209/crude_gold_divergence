"""Các lớp ngoại lệ riêng dùng chung cho mô-đun cấu hình và làm sạch của dau_vang."""


class LoiDuAn(Exception):
    """Lớp ngoại lệ gốc cho mọi lỗi chủ động phát ra trong chương trình."""


class LoiCauHinh(LoiDuAn):
    """Phát ra khi tệp cau_hinh.yaml thiếu khóa hoặc có giá trị không hợp lệ."""


class LoiThieuCot(LoiDuAn):
    """Phát ra khi bảng dữ liệu thiếu một hoặc nhiều cột bắt buộc."""


class LoiDuLieuRong(LoiDuAn):
    """Phát ra khi bảng dữ liệu rỗng hoặc một cột trọng yếu toàn giá trị thiếu."""
