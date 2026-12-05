# Phân tích sự biến động và phân kỳ giữa giá dầu thô – nhiên liệu và giá vàng Mỹ và EU giai đoạn 2000–2026

> **Môn học:** `MTH10605 — Python cho Khoa học Dữ liệu` · **Lớp:** `24KDL` · **Python:** `3.12.5` · **Nguồn dữ liệu:** `2 Public REST API (0% cào web)`

---

### Quy tac commit va lam viec nhom tren du an

#### 1. Quy trình nhánh (Branching Workflow — Bài 18)
Không commit trực tiếp các thay đổi lớn lên nhánh `main`. Mỗi thành viên tạo nhánh riêng theo quy ước:

| Tiền tố nhánh | Mục đích | Ví dụ |
| :--- | :--- | :--- |
| `feat/` | Thêm tính năng, lớp hoặc mô-đun mới | `feat/nap-du-lieu`, `feat/lam-sach`, `feat/bieu-do` |
| `fix/` | Sửa lỗi cụ thể | `fix/xu-ly-cot-ngay-jalali` |
| `test/` | Bổ sung ca kiểm thử `pytest` | `test/kiem-thu-lam-sach` |
| `docs/` | Cập nhật tài liệu, từ điển dữ liệu, README | `docs/cap-nhat-tu-dien-du-lieu` |

**Cách tạo nhánh mới và chuyển qua lại giữa các nhánh:**

```bash
# 1. Cập nhật nhánh main mới nhất trước khi tách nhánh
git switch main
git pull origin main

# 2. Tạo nhánh mới và chuyển ngay sang nhánh đó
git switch -c feat/lam-sach
# (Hoặc lệnh cũ tương đương: git checkout -b feat/lam-sach)

# 3. Xem danh sách tất cả nhánh (nhánh hiện tại có dấu *)
git branch -a

# 4. Chuyển qua lại giữa các nhánh đã có
git switch main
git switch feat/lam-sach
# (Hoặc lệnh cũ tương đương: git checkout main / git checkout feat/lam-sach)

# 5. Đẩy nhánh mới lên GitHub lần đầu (các lần sau chỉ cần git push)
git push -u origin feat/lam-sach
```

> **Lưu ý khi chuyển nhánh:** Nên `git commit` (hoặc `git stash`) mọi thay đổi đang làm dở trước khi chuyển nhánh để tránh mất hoặc mang nhầm thay đổi sang nhánh khác.

- Trước khi gộp (Pull Request / Merge) vào `main`: kéo `main` mới nhất về nhánh của mình và chạy `pytest -q` qua hết `100%`.

#### 2. Chỉ tiêu & quy tắc thông điệp commit (Mục 5.8)
- **Chỉ tiêu:** Tối thiểu **`5 commit / thành viên`**, rải đều trong 4 tuần (không dồn toàn bộ vào 1 lần commit cuối).
- **Nguyên tắc 1 commit logic:** Mỗi commit gom **1 thay đổi logic trọn vẹn** để dễ rà soát và khớp với bảng `PHAN_CONG.md` *(một công việc có thể được chia thành nhiều commit cho các task nhỏ trong đó, nhưng mỗi commit phải có ý nghĩa hợp lý — kiểu như viết hoàn chỉnh 1 hàm/1 bước xử lý trong bài code)*.
- **Cấu trúc thông điệp commit (ngắn gọn ≤ 72 ký tự, mô tả rõ việc đã làm):** `<tien-to>(<pham-vi>): <mo ta viec da lam>` *(phần `(<pham-vi>)` có thể bỏ nếu áp dụng chung cho cả dự án)*.

| Tiền tố commit | Mục đích | Ví dụ |
| :--- | :--- | :--- |
| `feat` | Thêm tính năng, lớp hoặc hàm mới | `feat(lam-sach): cai dat BoLamSach va thong_ke_lam_sach` |
| `fix` | Sửa lỗi logic, dữ liệu hoặc ca biên | `fix(lam-sach): sua quy doi don vi GAL sang BBL` |
| `test` | Thêm hoặc cập nhật ca kiểm thử `pytest` | `test(lam-sach): bo sung kiem thu bat bien cho thong_ke_lam_sach` |
| `docs` | Cập nhật tài liệu, README, từ điển dữ liệu, notebook | `docs(readme): cap nhat cau truc thu muc va quy tac nhanh` |
| `refactor` | Tái cấu trúc mã nguồn không đổi hành vi | `refactor(cau-hinh): tach ham kiem tra tham so so` |
| `chore` | Việc cấu hình chung, `.gitignore`, khởi tạo khung tệp | `chore: khoi tao khung tep va cau hinh gitignore` |

  - **Đạt:** `feat(nap): them lop BoNapEia va kiem tra thieu cot`, `fix(lam-sach): sua quy doi don vi GAL sang BBL`, `test(lam-sach): bo sung kiem thu bat bien cho thong_ke_lam_sach`.
  - **Cấm:** `update`, `fix`, `test`, `commit lan 3`, `sua loi`, `done`.

> [!IMPORTANT]
> **Quy tắc an toàn kho mã & dữ liệu:**
> - **Không commit các thư mục/tệp trong `.gitignore` lên GitHub:** `data/`, `ket_qua/`, `.venv/`, `__pycache__/`, `.env` *(chứa `EIA_API_KEY` cá nhân)*, `notes/`, `references/`.
> - Không viết đường dẫn tuyệt đối (`/Users/...`, `D:\...`), không để lại `print()` dò lỗi hay mã chết.
> - Mọi thành viên phải hiểu và giải thích được từng dòng mã mình đứng tên (phục vụ vấn đáp).

### Huong dan tao moi truong ao va cai dat thu vien


**Bước 1 — Tạo môi trường ảo `.venv` tại thư mục gốc dự án:**
```bash
python -m venv .venv
```
*(Trên macOS/Linux nếu máy dùng lệnh `python3`, chạy `python3 -m venv .venv`.)*

**Bước 2 — Kích hoạt môi trường ảo:**
- **macOS / Linux:**
  ```bash
  source .venv/bin/activate
  ```
- **Windows (PowerShell):**
  ```powershell
  .venv\Scripts\Activate.ps1
  ```
- **Windows (Command Prompt / CMD):**
  ```cmd
  .venv\Scripts\activate.bat
  ```

**Bước 3 — Cài đặt thư viện từ `requirements.txt`:**
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

**Bước 4 — Thoát môi trường ảo khi không dùng nữa:**
```bash
deactivate
```

---

## Cau hoi phan tich

> **Sự biến động giữa giá vàng với nhóm giá dầu thô và nhiên liệu Mỹ và EU đã thay đổi và phân kỳ như thế nào qua các chu kỳ kinh tế và sự kiện lớn giai đoạn 2000–2026, đồng thời phản ánh và tác động như thế nào đến nền kinh tế Mỹ và EU?**

---

## Nguon du lieu

| Tiêu chí | Nguồn 1: Giá Dầu thô & Nhiên liệu (U.S. EIA) | Nguồn 2: Giá Vàng Thế giới (Hugging Face) |
| :--- | :--- | :--- |
| **Tên nguồn** | U.S. EIA Open Data REST API v2 — *Petroleum Spot Prices* | Hugging Face Open Dataset — *Global Gold Price Daily* |
| **Trang giới thiệu** | [EIA API Browser (Spot Prices)](https://www.eia.gov/opendata/browser/petroleum/pri/spt) | [Farmaanaa/global_gold_price_daily](https://huggingface.co/datasets/Farmaanaa/global_gold_price_daily) |
| **API Endpoint** | `https://api.eia.gov/v2/petroleum/pri/spt/data/` | `https://datasets-server.huggingface.co/rows?dataset=Farmaanaa/global_gold_price_daily&config=mart&split=train` |
| **Phân trang** | `offset` / `length` (`5.000` dòng/trang) | `offset` / `length` (`100` dòng/trang) |
| **Nội dung** | 11 chuỗi giá giao ngay hàng ngày (2 dầu thô Brent, WTI & 9 nhiên liệu tinh chế Mỹ/EU) | Giá vàng thế giới hàng ngày (COMEX `GC=F`, đơn vị `USD/troy ounce`) |
| **Thời gian & Quy mô** | `02/01/1986 – 17/11/2026` (`92.587` dòng, `15,40 MB`) | `30/08/2000 – 23/09/2026` (`6.541` ngày giao dịch) |
| **Giấy phép** | **Public Domain** ([Điều khoản EIA](https://www.eia.gov/about/copyrights_reuse.php)) | **CC BY 4.0** |

---

## Cach chay

> [!NOTE]
> *Đang hoàn thiện mã nguồn — mục này sẽ được cập nhật đầy đủ dãy lệnh sao chép dán được: từ cài đặt môi trường, đặt dữ liệu vào `data/raw/`, chạy `python chay.py --giai-doan tat-ca` đến kiểm thử `pytest -q`.*

---

## Cau truc thu muc

```text
.
├── README.md                              # Tài liệu mô tả dự án (đúng 8 mục cấp hai)
├── PHAN_CONG.md                           # Bảng phân công và số commit từng thành viên
├── requirements.txt                       # Thư viện phụ thuộc (ghim phiên bản chính xác)
├── cau_hinh.yaml                          # Đường dẫn, ngưỡng, danh sách cột và seed
├── chay.py                                # Điểm vào duy nhất của chương trình
├── .gitignore                             # Loại trừ data/, ket_qua/, .venv/, __pycache__/...
├── data/
│   ├── raw/                               # Dữ liệu gốc từ API, CHỈ ĐỌC, không bao giờ sửa
│   ├── external/                          # Bảng tra cứu lấy từ nguồn ngoài
│   ├── interim/                           # Dữ liệu trung gian sinh ra từ mã
│   └── processed/                         # Dữ liệu sạch dùng cho khâu phân tích
├── src/
│   └── dau_vang/
│       ├── __init__.py                    # Xuất sáu hàm công khai theo Mục 5.2
│       ├── cau_hinh.py                    # Đọc cau_hinh.yaml, kiểm tra giá trị
│       ├── lop_co_so.py                   # Lớp trừu tượng và các lớp ngoại lệ dùng chung
│       ├── nap.py                         # Lớp và hàm nạp dữ liệu
│       ├── lam_sach.py                    # Lớp và hàm làm sạch dữ liệu
│       ├── phan_tich.py                   # Lớp và hàm tổng hợp, trả lời câu hỏi
│       └── bieu_do.py                     # Lớp và hàm vẽ biểu đồ
├── tests/
│   ├── du_lieu_mau/                       # Tệp nhỏ dùng cho kiểm thử, dưới 100 KB
│   ├── test_nap.py
│   ├── test_lam_sach.py
│   ├── test_phan_tich.py
│   └── test_bieu_do.py
├── notebooks/
│   └── 1.0-khao-sat-ban-dau.ipynb         # Notebook khảo sát ban đầu
├── ket_qua/
│   ├── hinh/                              # Biểu đồ xuất ra, định dạng png
│   ├── bang/                              # Bảng kết quả, định dạng csv
│   ├── tom_tat.json                       # Các số liệu chính theo khuôn Mục 5.4
│   └── nhat_ky.log                        # Nhật ký lần chạy gần nhất
└── tai_lieu/
    ├── BAO_CAO.pdf                        # Báo cáo cuối kỳ
    ├── SLIDE.pdf                          # Tệp trình chiếu bảo vệ
    └── tu_dien_du_lieu.md                 # Ý nghĩa, đơn vị, miền giá trị từng cột
```

---

## Danh sach lop
| `LoiDuAn`, `LoiCauHinh`, `LoiNguonDuLieu`, `LoiThieuCot`, `LoiDuLieuRong` | `src/dau_vang/lop_co_so.py` | Dinh nghia he ngoai le rieng ke thua tu `Exception` cho toan bo du an. |
| `BoTheoDoiNap` | `src/dau_vang/lop_co_so.py` | Theo doi so lan nap va so dong gan nhat, duoc chua ben trong bo nap du lieu. |
| `BoNapDuLieu` | `src/dau_vang/lop_co_so.py` | Lop truu tuong nen dinh nghia giao dien `nap` va kiem tra bang du lieu dau vao. |
| `BoNapEia` | `src/dau_vang/nap.py` | Nap va kiem tra du lieu tho nguon EIA dang chuoi, giu lai 8 cot chuan. |
| `BoNapVang` | `src/dau_vang/nap.py` | Nap va kiem tra du lieu tho nguon Gia Vang dang chuoi, doi ten cot chuan. |
| `BoHopNhatDuLieu` | `src/dau_vang/nap.py` | Hop nhat hai nguon EIA va Gia Vang theo khoa ngay thanh bang 14 cot chuoi tho. |
---

## Quyet dinh lam sach du lieu

| Khuyết tật gặp phải | Cách xử lý | Lý do chọn cách đó |
| :--- | :--- | :--- |
| **Giá trị thiếu:** `53.456` ô `"NA"` ở `area-name`; `407` dòng lệch ngày lễ khi ghép EIA–Vàng | Chuyển `"NA"` thành `NaN` (không xóa dòng); ghép theo ngày bằng `merge_asof(..., direction="backward")` | Xóa dòng sẽ làm mất `57,7%` dữ liệu EIA; `merge_asof` lùi giữ đủ phiên giao dịch mà không nhìn trước tương lai |
| **Bản ghi trùng:** `47` dòng trùng khóa `(period, series)` từ phân trang EIA | Khử trùng theo `(period, series)`, giữ bản ghi đầu tiên | Tránh đếm lặp làm sai lệch trung bình và tương quan |
| **Kiểu dữ liệu sai:** cột ngày và giá lưu dạng chuỗi `str`; cột lịch Jalali `period` ở nguồn Vàng | Ép kiểu sang `datetime64` và `float64`; loại cột lịch Jalali | Đảm bảo tính toán vector hóa chính xác và đồng nhất chuẩn Dương lịch |
| **Đơn vị chưa chuẩn hóa:** `$/BBL` (dầu thô) trộn với `$/GAL` (nhiên liệu tinh chế); Vàng dùng `$/oz` | Quy đổi `$/GAL × 42` về cùng đơn vị `$/BBL` (1 thùng = 42 gallon) | Cho phép so sánh trực tiếp dầu thô và nhiên liệu tinh chế trên cùng hệ đơn vị |

---

## Ket qua chinh

> [!NOTE]
> *Sẽ cập nhật các con số chính trùng khớp 100% với `ket_qua/tom_tat.json` sau khi hoàn thành giai đoạn phân tích.*

---

## Moi truong

- **Python:** `3.12.5` (môi trường ảo `.venv`)
- **Hệ điều hành đã chạy thử:** macOS *(xem chi tiết các bước tạo `.venv` và cài `requirements.txt` ở mục `Huong dan tao moi truong ao va cai dat thu vien` phía đầu trang)*
