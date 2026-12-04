# Phân công công việc — Giai đoạn Base (Đợt 1)

**Danh sách thành viên nhóm:**
- `24280102` — Nguyễn Hoàng Sang
- `24280094` — Đỗ Quang Phong
- `24280015` — Trần Quang Huy
- `24280002` — Văn Gia Hy

---

## 1. Các lưu ý bắt buộc trước khi code

1. **Quy trình Git & Nhánh:**
   - Tạo nhánh riêng từ `main` trước khi làm (`feat/...`, `test/...`, `docs/...`), **không** code trực tiếp trên `main`.
   - Commit theo tiền tố `<tien-to>(<pham-vi>): <mo ta viec da lam>` (xem chi tiết trong `README.md`); mỗi thành viên đảm bảo đủ số commit rải đều, không dồn 1 commit.
   - Trước khi tạo Pull Request vào `main`, kéo `main` mới nhất về nhánh của mình và chạy `pytest -q` phải qua `100%`.
2. **Thứ tự phối hợp:**
   - Hai phần **`lop_co_so.py`** và **`cau_hinh.py` + `cau_hinh.yaml`** cần chốt tên lớp/thuộc tính và merge vào `main` trước để `nap.py` và `lam_sach.py` import dùng chung, tránh lệch tên khi ghép.
3. **Quy ước mã nguồn (Mục 5.6 — `DoAn_CuoiKy.pdf`):**
   - Tuân thủ **PEP 8**: tên lớp `CamelCase`, tên hàm/biến `chu_thuong_gach_duoi`, dòng tối đa `100` ký tự, thụt lề `4` khoảng trắng, đặt tên không dấu thống nhất.
   - Mọi hàm/phương thức công khai đều có **type hints** (chú thích kiểu tham số và giá trị trả về) và **docstring** (theo khuôn `Tham so / Tra ve / Ngoai le` ở Mục 5.6).
   - Ghi nhật ký bằng `logging`.
   - Nếu một lớp đối tượng lớn, nhiều hàm quá thì có thể chia nhỏ để dễ quản lý và dễ hiểu hơn (VD: BoLamSach chia làm các lớp con nhỏ nữa như: LamSachKhuyet, LamSachDongLap,...)
4. **Quy tắc dữ liệu & đường dẫn (Mục 4.1 & 5.7):**
   - `data/raw/` là **CHỈ ĐỌC** — tuyệt đối không sửa tay và không ghi tệp vào đó.
   - Mọi đường dẫn phải là **đường dẫn tương đối** tính từ thư mục gốc kho (cấm `/Users/...`, `D:\...`), tham số đọc từ `cau_hinh.yaml` chứ không viết cứng trong mã.
   - Kiểm thử (`pytest -q`) phải chạy **ngoại tuyến**, không cần mạng và không đọc từ `data/` (dùng tệp mẫu `< 100 KB` trong `tests/du_lieu_mau/`).
5. **Tài liệu & Vấn đáp:**
   - Làm xong phần nào phải tự cập nhật mục tương ứng trong `tai_lieu/tu_dien_du_lieu.md` và `README.md` (`Danh sach lop`, `Quyet dinh lam sach du lieu`).
   - Mọi thành viên phải hiểu và giải thích được từng dòng mã mình đứng tên khi bảo vệ vấn đáp cá nhân.
   - Mỗi buổi họp chốt src sẽ giới thiệu lại code của mình để mọi người cùng nắm cho phần vấn đáp.

---

## 2. Bảng phân công Đợt 1 (Bản Base)

| Người phụ trách | Công việc | Tệp phụ trách | Yêu cầu | Deadline | Commit ID |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `*Văn Gia Hy*` | Xây dựng hệ ngoại lệ riêng và lớp trừu tượng nền cho khâu nạp dữ liệu; cập nhật phần lớp của mình vào `README.md`. | `src/dau_vang/lop_co_so.py`, `notebooks/0.1-kiem-thu-lop-co-so.ipynb`  | - Đọc `DoAn_CuoiKy.pdf`: Mục 5.1 (tr. 7–8), Mục 5.6 (tr. 11), Mục 6.1 (tr. 12).<br>- Chốt tên vài ngoại lệ: `LoiDuAn`, `LoiCauHinh`, `LoiNguonDuLieu`, `LoiThieuCot`, `LoiDuLieuRong`.<br>- Tên lớp trừu tượng: `BoNapDuLieu`. | 20h00 thứ Bảy, ngày 5/12/2026 | |
| `*Đỗ Quang Phong*` | Thiết lập tệp cấu hình YAML và viết lớp đọc, kiểm tra tính hợp lệ của cấu hình; cập nhật mục lớp của mình vào `README.md`. | `cau_hinh.yaml`, `src/dau_vang/cau_hinh.py`, `notebooks/0.2-kiem-thu-cau-hinh.ipynb`  | - Đọc `DoAn_CuoiKy.pdf`: Mục 5.1 (tr. 7–8), Mục 5.5 (tr. 10–11), Mục 5.6–5.7 (tr. 11), Mục 6.1 (tr. 12).<br>- Chốt tên lớp: `CauHinh`. | 20h00 thứ Bảy, ngày 5/12/2026 | |
| `*Trần Quang Huy*` | Xây dựng lớp nạp hai nguồn dữ liệu thô (EIA và Vàng), hợp nhất thô thành bảng đầu vào, viết kiểm thử và cập nhật từ điển dữ liệu nguồn thô & bảng hợp nhất. | `src/dau_vang/nap.py`, `src/dau_vang/__init__.py`, `tests/test_nap.py`, `tests/du_lieu_mau/`, `notebooks/1.1-kiem-thu-nap.ipynb`, `tai_lieu/tu_dien_du_lieu.md` | - Đọc `DoAn_CuoiKy.pdf`: Mục 4.1 (tr. 7), Mục 5.1–5.2 (tr. 7–9), Mục 5.5–5.6 (tr. 10–11), Mục 6.1 (tr. 12), Mục 8.3 (tr. 15).<br>- Đầu ra `nap_du_lieu`: `pd.DataFrame` 14 cột chuỗi thô, merge theo period và date_greg. | 20h00 thứ Bảy, ngày 5/12/2026 | |
| `*Nguyễn Hoàng Sang*` | Xây dựng lớp và hàm làm sạch bốn khuyết tật dữ liệu, thống kê trước – sau, viết bộ kiểm thử đơn vị và cập nhật phần làm sạch trong từ điển dữ liệu & `README.md`. | `src/dau_vang/lam_sach.py`, `src/dau_vang/__init__.py`, `tests/test_lam_sach.py`, `tests/du_lieu_mau/hop_nhat_mau.csv`, `notebooks/2.0-kiem-thu-lam-sach.ipynb`, `tai_lieu/tu_dien_du_lieu.md` | - Đọc `DoAn_CuoiKy.pdf`: Mục 4.1 (tr. 7), Mục 5.1–5.2 (tr. 7–9), Mục 5.5–5.7 (tr. 10–11), Mục 6.1 (tr. 12), Mục 8.3 (tr. 15).<br>- Chốt lớp: `BoLamSach`. | 20h00 thứ Bảy, ngày 5/12/2026| `e812f79`, `fda7009`, `3206cf7`, `5c5ce59` *(nhánh `feat/lam-sach`)* |

---

> **Ghi chú trước khi nộp đồ án cuối kỳ (Mục 5.8 — `DoAn_CuoiKy.pdf`):** Khi hoàn thành cả 2 đợt và chuẩn bị nộp bài, thu gọn `PHAN_CONG.md` về **đúng 1 bảng 4 cột chuẩn** (`MSSV | Họ tên | Các mô-đun và lớp phụ trách | Số commit`) khớp với lịch sử Git.
