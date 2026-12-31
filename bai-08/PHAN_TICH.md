# Phân tích lỗi công cụ phát hiện tác dụng phụ (`kiem_tra_tac_dung_phu.py`)

## 1. Chạy tay với `ai_cheapest` và `([30, 10, 20], 2)`
- Sau dòng `before = list(args)`, `before[0]` và `args[0]` **vẫn là cùng một đối tượng `list` trong bộ nhớ** (`before[0] is args[0]` là `True`), vì `list(args)` chỉ tạo bản sao nông cho tuple `args` bên ngoài chứ không sao chép từng phần tử bên trong.
- Khi `ai_cheapest` gọi `prices.sort()`, nó sắp xếp trực tiếp danh sách đó tại chỗ. Sau lời gọi:
  - `args[0]` = `[10, 20, 30]`
  - `before[0]` = `[10, 20, 30]`

## 2. Vì sao `old != new` luôn cho `False` và cách chụp đúng
- Vì `old` (`before[i]`) và `new` (`args[i]`) cùng trỏ tới một `list` hoặc `dict`, nên mọi thay đổi do hàm gây ra đều phản ánh trên cả hai biến. Khi so sánh `old != new`, Python luôn so hai tham chiếu trỏ tới cùng một dữ liệu đã bị sửa, dẫn đến kết quả luôn là `False`.
- Cách chụp đúng: Tạo bản sao cho từng tham số nếu tham số đó là `list` hoặc `dict`:
  - `list(arg)` nếu `isinstance(arg, list)`
  - `dict(arg)` nếu `isinstance(arg, dict)`
  - Giữ nguyên `arg` với các kiểu dữ liệu khác.

## 3. Lỗi thụt lề của lệnh `return "giữ nguyên dữ liệu"`
- Lệnh `return "giữ nguyên dữ liệu"` đang nằm **bên trong vòng lặp `for`**, cùng cấp với `if old != new:`.
- Hậu quả với hàm có từ hai tham số trở lên: Nếu tham số thứ nhất không bị sửa, vòng lặp kết thúc ngay ở lần lặp đầu tiên và trả về `"giữ nguyên dữ liệu"`, **bỏ qua hoàn toàn các tham số phía sau**.
- Cách sửa: Đưa `return f"giữ nguyên dữ liệu{error_suffix}"` **ra ngoài vòng lặp `for`**, để chỉ trả về kết quả này sau khi đã kiểm tra hết mọi tham số.

## 4. Lỗi đánh số thứ tự tham số
- Hàm `enumerate(zip(before, args))` mặc định đếm `position` bắt đầu từ **0**.
- Cách sửa: Truyền thêm `start=1` vào `enumerate`: `enumerate(zip(before, args), start=1)`.

## 5. Xử lý ngoại lệ khi hàm báo lỗi
- `ai_first([])` ném ra ngoại lệ `IndexError` bên trong `check_input`. Do không có khối `try ... except`, ngoại lệ không được bắt nên chương trình dừng đột ngột và không in ra kết quả.
- Sau khi sửa, công cụ bắt ngoại lệ, ghi nhận tên loại lỗi (`type(e).__name__`), vẫn tiếp tục so sánh dữ liệu trước và sau, rồi nối thêm ` (hàm báo <tên loại lỗi>)` vào cuối chuỗi trả về. Với `ai_first([])`, kết quả là:
  `giữ nguyên dữ liệu (hàm báo IndexError)`
- Ví dụ hàm vừa sửa dữ liệu vừa báo lỗi:
  ```python
  def mutate_then_fail(items):
      items.append(99)
      raise ValueError("lỗi")