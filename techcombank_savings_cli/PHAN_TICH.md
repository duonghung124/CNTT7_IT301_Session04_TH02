# Phân tích và Thiết kế: Techcombank Savings CLI

## 1. Phân tích Input / Output và Xử lý Bẫy dữ liệu

### Chức năng 1: Nhập tiền gửi và lãi suất
- **Input:**
  - `tiền gửi` (chuỗi số nguyên dương, đơn vị đồng).
  - `lãi suất` (chuỗi số thực không âm, đơn vị %/năm, chấp nhận dấu `,` hoặc `.`, quy đổi ra điểm cơ bản `rate_bps = round(rate * 100)`).
- **Output (thường):** Lưu trạng thái tiền gửi và lãi suất; in `Đã lưu: gửi <tiền>, lãi <lãi suất>%/năm.`
- **Bẫy 4 (Nhập sai):** Nhập chữ, số âm, tiền gửi <= 0, lãi suất âm hoặc quá lớn -> ném `ValueError`, in `Lỗi: <thông báo>` và quay lại menu.

### Chức năng 2: Số dư sau n tháng (`balance_after`)
- **Input:** `principal` (tiền gửi), `rate_bps` (lãi suất điểm cơ bản), `months` (số nguyên từ 1 đến 600).
- **Output (thường):** In `Sau <n> tháng: <số dư>`.
- **Trường hợp chưa nhập chức năng 1:** In `Chưa nhập tiền gửi và lãi suất (chức năng 1).`
- **Bẫy 4 (Nhập sai):** Số tháng không phải số nguyên hoặc nằm ngoài `[1, 600]` -> in `Lỗi: <thông báo>`.

### Chức năng 3: Số tháng để đạt mục tiêu (`months_to_reach`)
- **Input:** `principal`, `rate_bps`, `target` (số tiền mục tiêu, số nguyên dương).
- **Output (thường):** In `Cần <k> tháng để đạt <tiền>.`
- **Trường hợp chưa nhập chức năng 1:** In `Chưa nhập tiền gửi và lãi suất (chức năng 1).`
- **Bẫy 1 (Không bao giờ đạt mục tiêu):** Khi `principal < target` nhưng lãi 1 tháng `principal * rate_bps // 120000 == 0` -> ném `ValueError("Số dư không tăng, không bao giờ đạt mục tiêu")`.
- **Bẫy 2 (Cần quá nhiều tháng):** Khi số tháng vượt quá `600` mà vẫn chưa đạt `target` -> ném `ValueError("Cần hơn 600 tháng để đạt mục tiêu")`.
- **Bẫy 3 (Đã đạt mục tiêu):** Khi `target <= principal` -> trả về `0` tháng.
- **Bẫy 4 (Nhập sai):** Mục tiêu nhập sai định dạng hoặc <= 0 -> in `Lỗi: <thông báo>`.

### Chức năng 4: Bảng số dư cuối mỗi năm (`yearly_table`)
- **Input:** `principal`, `rate_bps`, `years` (số nguyên từ 1 đến 50).
- **Output (thường):** Danh sách số dư cuối mỗi năm, in từng dòng `Năm <i>: <tiền>`.
- **Trường hợp chưa nhập chức năng 1:** In `Chưa nhập tiền gửi và lãi suất (chức năng 1).`
- **Bẫy 4 (Nhập sai):** Số năm không phải số nguyên hoặc nằm ngoài `[1, 50]` -> in `Lỗi: <thông báo>`.

### Chức năng 5: Thoát
- **Input:** Chọn `5`.
- **Output:** Kết thúc vòng lặp menu và thoát chương trình.

---

## 2. Luồng chương trình (Mã giả)

```text
Khởi tạo principal = None, rate_bps = None

Lặp vô hạn:
    In menu 1..5
    Đọc lựa chọn choice
    Nếu choice == "1":
        Thử đọc & parse tiền gửi, lãi suất
        Nếu hợp lệ: lưu principal, rate_bps; in xác nhận
        Nếu lỗi ValueError as e: in "Lỗi: " + e
    Ngược lại nếu choice trong {"2", "3", "4"}:
        Nếu principal là None hoặc rate_bps là None:
            In "Chưa nhập tiền gửi và lãi suất (chức năng 1)."
            Tiếp tục vòng lặp
        Thực hiện chức năng tương ứng trong khối try...except ValueError as e:
            In kết quả hoặc in "Lỗi: " + e
    Ngược lại nếu choice == "5":
        Thoát vòng lặp
    Ngược lại:
        In "Lỗi: Lựa chọn không hợp lệ (chọn 1-5)."
```

---

## 3. Thiết kế các hàm đệ quy

### a. `balance_after(principal, rate_bps, months)`
- **Trường hợp cơ sở:** `months == 0` -> trả về `principal`.
- **Bước đệ quy:** Tính lãi 1 tháng `interest = principal * rate_bps // 120000`, gọi đệ quy `balance_after(principal + interest, rate_bps, months - 1)`.
- **Đảm bảo dừng:** Tham số `months` là số nguyên không âm (trong `[0, 600]`), mỗi lần gọi giảm đúng 1 đơn vị nên chắc chắn chạm `0` sau đúng `months` bước (kể cả khi `interest == 0`).

### b. `months_to_reach(principal, rate_bps, target, elapsed=0)`
- **Trường hợp cơ sở:**
  1. `principal >= target` -> trả về `elapsed` (xử lý luôn Bẫy 3: trả về `0` khi `target <= principal`).
  2. `elapsed >= 600` -> ném `ValueError("Cần hơn 600 tháng để đạt mục tiêu")` (Bẫy 2).
  3. `interest == 0` (với `interest = principal * rate_bps // 120000`) -> ném `ValueError("Số dư không tăng, không bao giờ đạt mục tiêu")` (Bẫy 1).
- **Bước đệ quy:** Gọi `months_to_reach(principal + interest, rate_bps, target, elapsed + 1)`.
- **Đảm bảo dừng:** Nếu lãi bằng 0, hàm dừng ngay ở bước kiểm tra cơ sở thứ 3. Nếu lãi > 0, `elapsed` tăng đúng 1 ở mỗi bước và bị chặn trên tại `600`, đồng thời `principal` tăng nghiêm ngặt, nên chắc chắn dừng.

### c. `yearly_table(principal, rate_bps, years)`
- **Trường hợp cơ sở:** `years == 0` -> trả về danh sách rỗng `[]`.
- **Bước đệ quy:** Tính số dư sau 12 tháng `next_balance = balance_after(principal, rate_bps, 12)`, sau đó trả về `[next_balance] + yearly_table(next_balance, rate_bps, years - 1)`.
- **Đảm bảo dừng:** `years` nằm trong `[1, 50]`, giảm 1 sau mỗi lần gọi nên chắc chắn chạm `0` sau đúng `years` bước.

---

## 4. Độ sâu đệ quy của `months_to_reach` và giới hạn 600 tháng

- **Số tầng gọi tối đa:** `601` tầng (gồm lần gọi ban đầu với `elapsed = 0` và tối đa `600` lần gọi đệ quy với `elapsed` từ `1` đến `600`).
- **Vì sao giới hạn 600 tháng tránh được `RecursionError`:**
  - Python có giới hạn độ sâu ngăn xếp đệ quy mặc định (`sys.getrecursionlimit()`) là **1000** khung gọi (stack frames).
  - Nếu không có giới hạn 600 tháng, các mục tiêu lớn hoặc lãi suất rất nhỏ sẽ cần hàng nghìn tháng, vượt ngưỡng 1000 tầng và gây tràn ngăn xếp (`RecursionError`).
  - Giới hạn `600` tầng (cộng thêm vài tầng của `main()` và hàm gọi) luôn nhỏ hơn rất nhiều so với ngưỡng `1000`, đảm bảo chương trình an toàn tuyệt đối mà không cần thay đổi giới hạn hệ thống.
