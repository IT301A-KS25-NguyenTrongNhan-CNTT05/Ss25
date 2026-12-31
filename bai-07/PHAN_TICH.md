# Phân tích lỗi hàm đo hiệu năng (`do_hieu_nang.py`)

## 1. Tính tay thời gian thật với n = 1.000 và phạm vi bấm giờ hiện tại
- Thời gian thật của một lần `scan_catalog` không bị máy làm chậm:
  `0.002 * 1000 / 1000 + 0 = 0.002 giây = 2.000 ms`
- Thời gian của một lần `load_catalog(1000)`:
  `0.05 * 1000 / 1000 = 0.05 giây = 50.000 ms`
- Giữa hai lần đọc đồng hồ (`start = clock()` và `elapsed = clock() - start`), mã hiện tại bấm giờ cả hai việc: `data = make_input(n)` (tạo dữ liệu) và `func(data)` (chạy hàm cần đo cộng với nhiễu `NOISE`).

## 2. Lỗi đặt việc tạo dữ liệu vào trong phần bấm giờ
- Dòng gây lỗi: `data = make_input(n)` nằm trong vòng lặp `for _ in range(repeat):` và ngay sau dòng `start = clock()`.
- Trái với bước: **B1** (gọi `make_input(n)` một lần, ngoài phần bấm giờ) và **B2** (chỉ đặt lời gọi `func(data)` giữa hai lần đọc đồng hồ).
- Số lần bị gọi thừa cho mỗi kích thước `n`: `repeat - 1` lần. Với `repeat = 5`, `make_input(n)` bị gọi thừa **4 lần** cho mỗi `n`.

## 3. Lỗi chọn lần chạy và giá trị khởi tạo `best`
- Mã hiện tại khởi tạo `best = 0` và kiểm tra `if elapsed > best:` nên giữ lại **lần chạy lớn nhất (chậm nhất)**.
- Lần chậm nhất không đại diện cho chi phí thực của hàm vì nó chịu ảnh hưởng nhiều nhất từ nhiễu bên ngoài (`NOISE`).
- Cách sửa: Khởi tạo `best = float("inf")` và đổi điều kiện thành `if elapsed < best:`.

## 4. Nguyên nhân hiển thị "0.056 ms" ở n = 1.000
- Với `n = 1.000`, `repeat = 5`, lần chạy chậm nhất rơi vào `NOISE[0] = 0.004` giây:
  `0.05 (load_catalog) + 0.002 (scan_catalog) + 0.004 (NOISE) = 0.056 giây`
- Đồng hồ `clock()` trả về đơn vị **giây**, nhưng mã nguồn đưa trực tiếp `best` vào `rows.append((n, best))` mà **thiếu phép nhân với 1000** để đổi sang **mili giây**.

## 5. Tính tay bốn dòng của bảng sau khi sửa
Dãy `NOISE = [0.004, 0.0, 0.001, 0.0005, 0.002]` lặp theo chu kỳ 5. Với `repeat = 5`, ở cả 4 kích thước, lần chạy nhỏ nhất đều rơi vào **lần chạy thứ 2** (`NOISE[1] = 0.0` giây).

| n | Thời gian nhỏ nhất (giây) | Lần chạy được giữ | Thời gian (ms) | Tỉ lệ so với dòng trên |
| ---: | :--- | :--- | ---: | :--- |
| 1000 | 0.002 * 1000 / 1000 + 0.0 = 0.002 | Lần 2 (`NOISE[1] = 0.0`) | 2.000 ms | |
| 2000 | 0.002 * 2000 / 1000 + 0.0 = 0.004 | Lần 2 (`NOISE[1] = 0.0`) | 4.000 ms | x2.0 |
| 4000 | 0.002 * 4000 / 1000 + 0.0 = 0.008 | Lần 2 (`NOISE[1] = 0.0`) | 8.000 ms | x2.0 |
| 8000 | 0.002 * 8000 / 1000 + 0.0 = 0.016 | Lần 2 (`NOISE[1] = 0.0`) | 16.000 ms | x2.0 |

## 6. Lợi ích của tham số `clock`
- Giúp tách biệt logic đo hiệu năng khỏi đồng hồ hệ thống `time.perf_counter`.
- Khi viết test, có thể truyền đồng hồ giả lập (`SimClock`) để kết quả hoàn toàn ổn định, không phụ thuộc tốc độ máy chạy test, chạy nhanh tức thì và dễ chủ động kiểm thử các kịch bản nhiễu.

## 7. Năm bộ thử cho `measure`

| STT | Kịch bản | Thiết lập | Kết quả mong đợi | Kết quả thật |
| :-: | :--- | :--- | :--- | :--- |
| 1 | `repeat = 1` | `n = 1000`, `repeat = 1`, `NOISE[0] = 0.004` | `[(1000, 6.0)]` | `[(1000, 6.0)]` (Đạt) |
| 2 | `sizes` rỗng | `sizes = []` | `[]` | `[]` (Đạt) |
| 3 | Lần chậm nhất nằm đầu | `NOISE = [0.01, 0.0, 0.0, 0.0, 0.0]`, `n = 1000` | `[(1000, 2.0)]` | `[(1000, 2.0)]` (Đạt) |
| 4 | Lần chậm nhất nằm cuối | `NOISE = [0.0, 0.0, 0.0, 0.0, 0.01]`, `n = 1000` | `[(1000, 2.0)]` | `[(1000, 2.0)]` (Đạt) |
| 5 | `make_input` rất chậm | `make_input` tốn 5.0 s, `func` tốn 0.002 s, `n = 1000` | `[(1000, 2.0)]`, gọi `make_input` đúng 1 lần | `[(1000, 2.0)]`, gọi 1 lần (Đạt) |