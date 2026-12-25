# Phân tích và thiết kế: danh sách chờ nâng hạng Vietnam Airlines

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem danh sách ưu tiên | Không (chọn `1`) | Các dòng `<stt>. <mã> <tên> \| <hạng> \| <điểm> điểm \| <giờ>` | Không sửa `waitlist` gốc; hạng thẻ theo `TIER_RANK` |
| 2. Thêm hành khách chờ | `code`, `name`, `tier_text`, `points_text`, `time_text` (`str`) | `Đã thêm <MÃ>` | `Lỗi: Mã hành khách phải có dạng VN và 4 chữ số`, `Lỗi: Hành khách đã trong danh sách chờ: <MÃ>`, `Lỗi: Tên hành khách không được để trống`, `Lỗi: Hạng thẻ phải là một trong: Bạch kim, Vàng, Titan, Bạc, Thường`, `Lỗi: Điểm tích lũy phải là số nguyên từ 0 đến 10000000`, `Lỗi: Giờ check-in phải có dạng HH:MM` |
| 3. Cấp ghế Thương gia | `seats_text` (`str`) | `Được nâng hạng:`, danh sách `show_rows`, `Còn <n> hành khách chờ` | `Lỗi: Danh sách chờ đang trống`, `Lỗi: Số ghế phải từ 1 đến <n>`; người còn lại giữ thứ tự đăng ký |
| 4. Thoát | Không (chọn `4`) | `Tạm biệt!` | Dừng vòng lặp sạch sẽ |

## 2. Luồng chương trình

1. Khởi tạo `waitlist = make_waitlist()`.
2. Vòng lặp menu:
   - Gọi `show_menu()`, đọc `choice = input("Chọn chức năng (1-4): ").strip()`.
   - `1`: `show_rows(priority_list(waitlist))`.
   - `2`: nhập 5 trường, gọi `add_passenger(...)`, in `Đã thêm <mã>` hoặc `Lỗi: <msg>`.
   - `3`: nếu `waitlist` rỗng thì in `Lỗi: Danh sách chờ đang trống`; ngược lại nhập số ghế, gọi `upgrade(...)`, in danh sách được nâng hạng và `Còn <n> hành khách chờ`.
   - `4`: in `Tạm biệt!` và thoát.
   - Khác: in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.`.

## 3. Khóa tuple, chạy tay

- Khóa của `priority_list`: `(TIER_RANK[r[2]], -r[3], r[4], r[0])`. Python so sánh lần lượt từng phần tử theo chiều tăng dần:
  1. `TIER_RANK[tier]` (0..4): hạng cao đứng trước.
  2. `-points`: điểm cao đứng trước.
  3. `time` (`HH:MM`): check-in sớm đứng trước.
  4. `code`: mã nhỏ đứng trước.
- Chạy tay trên 7 hành khách mẫu:
  - `VN1003` Chi: `(0, -150000, "07:20", "VN1003")`
  - `VN1007` Khánh: `(1, -120000, "07:05", "VN1007")`
  - `VN1004` Dũng: `(1, -88000, "06:30", "VN1004")`
  - `VN1002` Bình: `(1, -88000, "06:55", "VN1002")`
  - `VN1005` Giang: `(2, -61000, "06:10", "VN1005")`
  - `VN1001` An: `(3, -52000, "06:40", "VN1001")`
  - `VN1006` Hà: `(4, 0, "06:05", "VN1006")`
- Thứ tự kết quả: `VN1003`, `VN1007`, `VN1004`, `VN1002`, `VN1005`, `VN1001`, `VN1006`.

## 4. Hai cách làm sai và kết quả sai

- So tên hạng thẻ như chuỗi: `"Bạc"` và `"Bạch kim"` đều bắt đầu bằng `"B"`, nhưng `"a"` < `"ạ"` theo mã Unicode/thứ tự chữ cái nên xếp sai thứ tự ưu tiên; `"Thường"` đứng trên `"Vàng"`.
- Dùng khóa `(tier, points, time)` kèm `reverse=True`: đảo chiều cả `time` (giờ muộn lên trước thay vì sớm) và `code` (mã lớn lên trước).

## 5. Big-O

- `priority_list`: $O(n \log n)$ thời gian (một lần `sorted` trên $n$ bản ghi), $O(n)$ bộ nhớ cho list mới và khóa.
- `upgrade`: $O(n \log n)$ để lấy danh sách ưu tiên + $O(n)$ để lọc giữ lại người chưa được nâng hạng.
- Tra `TIER_RANK` là $O(1)$ vì `dict` dùng bảng băm (hash table), tra cứu khóa trực tiếp không phụ thuộc số lượng hạng thẻ.