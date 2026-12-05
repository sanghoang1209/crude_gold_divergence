# Từ điển dữ liệu (`tu_dien_du_lieu.md`)

Tài liệu này mô tả ý nghĩa, kiểu dữ liệu, đơn vị và miền giá trị của từng cột trong hai nguồn dữ liệu thô, bảng hợp nhất đầu vào và bảng dữ liệu sạch đầu ra của dự án **Phân tích sự biến động và phân kỳ giữa giá dầu thô – nhiên liệu và giá vàng Mỹ và EU giai đoạn 2000–2026**.

---

## 1. Nguồn dữ liệu thô (`data/raw/`, chỉ đọc)

### 1.1. `data/raw/eia_petroleum_spot_raw.csv` (U.S. EIA Open Data API v2)

| Tên cột | Kiểu gốc | Đơn vị | Ý nghĩa | Miền giá trị / Ví dụ |
| :--- | :---: | :---: | :--- | :--- |
| `period` | `str` | Ngày (`YYYY-MM-DD`) | Ngày giao dịch theo Dương lịch (khóa ghép) | `1986-01-02` đến `2026-11-17` |
| `duoarea` | `str` | — | Mã khu vực / điểm giao dịch | `ZEU`, `YCUOK`, `RGC`, ... |
| `area-name` | `str` | — | Tên khu vực giao dịch | `NEW YORK CITY`, `U.S. Gulf Coast`, `"NA"` |
| `product` | `str` | — | Mã nhóm sản phẩm dầu khí | `EPCBRENT`, `EPCWTI`, `EPMRU`, ... |
| `product-name` | `str` | — | Tên sản phẩm dầu khí | `UK Brent Crude Oil`, `WTI Crude Oil`, ... |
| `process` | `str` | — | Mã loại giao dịch | `PF4` |
| `process-name` | `str` | — | Mô tả loại giao dịch | `Spot Price FOB` |
| `series` | `str` | — | Mã định danh duy nhất của chuỗi giá | `RBRTE`, `RWTC`, `EER_EPMRU_PF4_RGC_DPG`, ... |
| `series-description` | `str` | — | Mô tả đầy đủ chuỗi thời gian | `Europe Brent Spot Price FOB...` |
| `value` | `str` | `$/BBL` hoặc `$/GAL` | Giá giao ngay dạng chuỗi số | Số dương dạng chuỗi, ví dụ `"92.94"` |
| `units` | `str` | — | Đơn vị tính của cột `value` | `$/BBL`, `$/GAL` |

### 1.2. `data/raw/hf_gold_daily_raw.csv` (Hugging Face `Farmaanaa/global_gold_price_daily`)

| Tên cột | Kiểu gốc | Đơn vị | Ý nghĩa | Miền giá trị / Ví dụ |
| :--- | :---: | :---: | :--- | :--- |
| `date_greg` | `str` | Ngày (`YYYY-MM-DD`) | Ngày giao dịch theo Dương lịch (khóa ghép) | `2000-08-30` đến `2026-09-23` |
| `period` | `str` | Ngày Jalali | Ngày theo lịch Ba Tư (Jalali) | Chuỗi `YYYY-MM-DD` lịch Jalali, ví dụ `"1405-07-01"` |
| `open` | `str` | `USD/oz` | Giá mở cửa phiên giao dịch vàng | Số dương dạng chuỗi, ví dụ `"4394.70"` |
| `high` | `str` | `USD/oz` | Giá cao nhất trong phiên | Số dương dạng chuỗi, ví dụ `"4407.50"` |
| `low` | `str` | `USD/oz` | Giá thấp nhất trong phiên | Số dương dạng chuỗi, ví dụ `"4345.29"` |
| `close` | `str` | `USD/oz` | Giá đóng cửa phiên giao dịch vàng | Số dương dạng chuỗi, ví dụ `"4351.30"` |

---

## 2. Bảng hợp nhất thô đầu vào (`hop_nhat_tho.csv`, đầu ra của `nap.py`)

Đầu ra của `nap_du_lieu` là `pd.DataFrame` gồm **14 cột chuỗi thô** (`str`), được ghép `left join` theo `period` (EIA) = `date_greg` (Vàng), giữ nguyên `"NA"`, bản ghi trùng và đơn vị gốc:

| STT | Tên cột | Kiểu | Đơn vị | Nguồn gốc & Ý nghĩa | Miền giá trị / Ghi chú |
| :---: | :--- | :---: | :---: | :--- | :--- |
| 1 | `period` | `str` | `YYYY-MM-DD` | Từ EIA `period` — ngày giao dịch Dương lịch | Khóa ghép chính |
| 2 | `duoarea` | `str` | — | Từ EIA `duoarea` — mã khu vực giao dịch | Mã khu vực ngắn |
| 3 | `area-name` | `str` | — | Từ EIA `area-name` — tên khu vực | Giữ nguyên `"NA"` nếu thiếu |
| 4 | `product` | `str` | — | Từ EIA `product` — mã sản phẩm dầu khí | Ví dụ `EPCBRENT`, `EPCWTI` |
| 5 | `product-name` | `str` | — | Từ EIA `product-name` — tên sản phẩm | Tên tiếng Anh |
| 6 | `series` | `str` | — | Từ EIA `series` — mã chuỗi giá | 11 chuỗi giá giao ngay |
| 7 | `value` | `str` | `$/BBL`, `$/GAL` | Từ EIA `value` — giá giao ngay dạng chuỗi | Chưa ép `float`, chưa quy đổi |
| 8 | `units` | `str` | — | Từ EIA `units` — đơn vị giá dầu/nhiên liệu | `$/BBL` hoặc `$/GAL` |
| 9 | `date_greg` | `str` | `YYYY-MM-DD` | Từ Vàng `date_greg` — ngày Dương lịch | Rỗng `""` nếu ngày EIA không khớp |
| 10 | `period_vang` | `str` | Ngày Jalali | Đổi tên từ Vàng `period` (lịch Ba Tư) | Giữ thô; rỗng `""` nếu không khớp |
| 11 | `gold_open` | `str` | `USD/oz` | Đổi tên từ Vàng `open` — giá mở cửa | Dạng chuỗi; rỗng `""` nếu không khớp |
| 12 | `gold_high` | `str` | `USD/oz` | Đổi tên từ Vàng `high` — giá cao nhất | Dạng chuỗi; rỗng `""` nếu không khớp |
| 13 | `gold_low` | `str` | `USD/oz` | Đổi tên từ Vàng `low` — giá thấp nhất | Dạng chuỗi; rỗng `""` nếu không khớp |
| 14 | `gold_close` | `str` | `USD/oz` | Đổi tên từ Vàng `close` — giá đóng cửa | Dạng chuỗi; rỗng `""` nếu không khớp |

---

## 3. Bảng dữ liệu sạch (`data/processed/dau_vang_sach.csv`, đầu ra của `lam_sach.py`)

---

## 4. Các chỉ số & cột phái sinh (đầu ra của `phan_tich.py`)

