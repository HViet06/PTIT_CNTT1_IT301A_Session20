# Phân tích và thiết kế: bảng kê bưu phẩm Viettel Post

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem các bưu cục | Không (chọn `1`) | `<stt>. <tên>: <m> bưu phẩm` | Vẫn in danh sách (có thể `0 bưu phẩm` nếu rỗng) |
| 2. Nhận bưu phẩm | `office_text` (`str`), `code` (`str`), `time_text` (`str`) | `Đã nhận <MÃ> tại bưu cục <tên>` | `Lỗi: Bưu cục phải từ 1 đến <k>`, `Lỗi: Mã bưu phẩm phải có dạng VP và 4 chữ số`, `Lỗi: Mã bưu phẩm đã có: <MÃ>`, `Lỗi: Giờ phải có dạng HH:MM từ 06:00 đến 21:00`, `Lỗi: Giờ nhận không được sớm hơn bưu phẩm cuối của bưu cục (<giờ>)` |
| 3. Xem bảng kê chung | Không (chọn `3`) | Các dòng `<stt>. <HH:MM> \| <MÃ>` và `Tổng <n> bưu phẩm, <c> phép so sánh` | Bẫy 2: rỗng, `0` phép so sánh; Bẫy 3: không đổi dữ liệu gốc |
| 4. Xem trong khung giờ | `start_text` (`str`), `end_text` (`str`) | Các dòng `<stt>. <HH:MM> \| <MÃ>` | `Lỗi: Giờ bắt đầu không được muộn hơn giờ kết thúc` hoặc `Không có bưu phẩm trong khung giờ này` |
| 5. Thoát | Không (chọn `5`) | `Tạm biệt!` | Dừng vòng lặp sạch sẽ |

## 2. Luồng chương trình

1. Khởi tạo `offices = make_offices()`.
2. Lặp vô hạn:
   - Gọi `show_menu()`, đọc `choice = input("Chọn chức năng (1-5): ").strip()`.
   - Nếu `choice == "1"`: in từng bưu cục và số lượng bưu phẩm.
   - Nếu `choice == "2"`: đọc bưu cục, mã, giờ; gọi `add_parcel(...)` trong `try/except ValueError`; in kết quả hoặc `Lỗi: <msg>`.
   - Nếu `choice == "3"`: gọi `merge_all(offices)`, gọi `show_rows(rows)`, in tổng số bưu phẩm và số phép so sánh.
   - Nếu `choice == "4"`: đọc giờ đầu/cuối; gọi `in_window(...)` trong `try/except ValueError`; in danh sách hoặc thông báo rỗng.
   - Nếu `choice == "5"`: in `Tạm biệt!` và thoát.
   - Khác: in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`.

## 3. Trộn lần lượt: giải thuật, lưu đồ, chạy tay

### Giải thuật `merge_all(offices)`
- Khởi tạo `acc = []`, `total_cmp = 0`.
- Với từng `(_, parcels)` trong `offices`:
  - `acc, cmp_count = merge_two(acc, parcels)`
  - `total_cmp += cmp_count`
- Trả về `(acc, total_cmp)`.

### Lưu đồ (dạng bước)
`[Bắt đầu]` -> `acc=[], cmp=0` -> `(Còn bưu cục?)`
- Có -> `acc, c = merge_two(acc, parcels)` -> `cmp += c` -> quay lại kiểm tra.
- Không -> `Trả về (acc, cmp)` -> `[Kết thúc]`.

### Chạy tay trên `make_offices()`
- Sau bưu cục 1 (Cầu Giấy, 3): `acc` = 3 mục, `total_cmp = 0`.
- Sau bưu cục 2 (Hà Đông, 2): `acc` = 5 mục (`06:55` chưa có, trộn với `07:10`, `07:10`, `08:40`, `09:00`, `10:05`), `cmp = 4`, `total_cmp = 4`.
- Sau bưu cục 3 (Long Biên, 3): `acc` = 8 mục, `cmp = 7`, `total_cmp = 11`.

## 4. Quy định cùng giờ

- Trong `merge_two(left, right)`, điều kiện `left[i][0] <= right[j][0]` ưu tiên lấy phần tử từ `left` trước khi bằng giờ.
- Vì `merge_all` tích lũy theo thứ tự từ bưu cục đầu đến bưu cục cuối (`acc` luôn là phần đã trộn của các bưu cục trước), mọi phần tử cùng giờ sẽ giữ đúng thứ tự bưu cục xuất hiện trong danh sách.

## 5. Chi phí khi có k bưu cục

- Với $k$ bưu cục, mỗi bưu cục $m$ bưu phẩm, trộn tuyến tính lần lượt tốn $\sum_{i=1}^{k-1} (im + m) \approx \frac{k^2 m}{2}$ phần tử được chép/so sánh (cấp $O(k^2 m)$).
- Cách trộn ít tốn hơn (chỉ mô tả): trộn theo từng cặp kiểu **chia để trị / merge sort theo cây nhị phân** (hoặc dùng `heapq.merge` theo min-heap kích thước $k$), giảm chi phí xuống $O(km \log k)$.