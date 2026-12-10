# Phân tích và thiết kế: lệnh chờ Agribank

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem lệnh chờ | Lựa chọn `1` | In từng lệnh `LCxxxx | tài khoản | số tiềnđ`; dòng `Tổng: <n> lệnh, <tổng tiền>` | Danh sách rỗng vẫn in `Tổng: 0 lệnh, 0đ` |
| 2. Nhập lệnh | Chuỗi tài khoản và chuỗi số tiền | `Đã nhập LCxxxx: <số tiền>. Còn <n> lệnh chờ.` | Tài khoản không đủ 13 chữ số hoặc có ký tự: `Lỗi: Số tài khoản phải gồm 13 chữ số`; tiền ngoài khoảng/thập phân/âm/rỗng: `Lỗi: Số tiền phải là số nguyên từ 10.000 đến 500.000.000` |
| 3. Xử lý lệnh | Chuỗi k | In từng lệnh đã xử lý, rồi `Còn <n> lệnh chờ.` | k không nguyên dương: `Lỗi: Số lệnh phải là số nguyên dương`; danh sách rỗng: `Lỗi: Không có lệnh chờ xử lý` |
| 4. Đo | Lựa chọn `4` | Bảng n, thời gian `pop(0)`, thời gian `remove_first` và dòng bộ nhớ | Không có bẫy dữ liệu riêng |
| 5. Thoát | Lựa chọn `5` | `Agribank cảm ơn quý khách!` rồi kết thúc | Menu khác 1-5: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

## 2. Luồng chương trình

```text
Bắt đầu:
  tạo danh sách OrderLine và nạp 4 lệnh mẫu
  lặp:
    in menu chính
    đọc choice
    nếu 1: duyệt head -> next và tính tổng
    nếu 2: đọc account, amount; submit kiểm tra; nếu hợp lệ add_last
    nếu 3: đọc k_text; process kiểm tra k và list; remove_first tối đa k lần
    nếu 4: bench_drain ngoài giờ rồi in bảng và memory_per_item
    nếu 5: in lời cảm ơn và kết thúc
    nếu khác: in thông báo menu sai
```

Khi lấy node cuối cùng, `remove_first` đặt `head=None`, `tail=None`, `size=0`. Lệnh nhập sau tạo node mới ở tail và mã được cấp tiếp theo nhờ `issued`.

## 3. Thời gian

| Thao tác | list | Danh sách liên kết | Lý do |
|---|---|---|---|
| Lấy một phần tử ở đầu | O(n) | O(1) | `pop(0)` dịch các phần tử còn lại; `remove_first` chỉ đổi `head`, `size` |
| Lấy hết n phần tử | O(n²) | O(n) | n lần `pop(0)` chi phí tổng n(n-1)/2; n lần `remove_first` mỗi lần O(1) |

Phiên bản Python, máy đo:

| n | pop(0) (ms) | remove_first (ms) |
|---|---|---|
| 10.000 | 8.3 | 2.1 |
| 20.000 | 23.9 | 2.5 |
| 40.000 | 105.2 | 5.2 |

Khi n gấp đôi từ 10.000 lên 20.000: `pop(0)` tăng khoảng 2.9 lần, `remove_first` tăng khoảng 1.2 lần. Khi n gấp đôi từ 20.000 lên 40.000: `pop(0)` tăng khoảng 4.4 lần, `remove_first` tăng khoảng 2.1 lần. Các biến thiên máy chạy có thể làm số thập phân khác nhẹ, nhưng `pop(0)` tăng nhanh hơn rõ rệt.

Số đo trên máy kiểm tra: Python 3.14.7, Windows 64-bit.

## 4. Bộ nhớ

Theo công thức yêu cầu trên máy kiểm tra:

- Mỗi ô list: `8 byte`
- Mỗi node: `136 byte`
- Bộ nhớ `40.000` ô list: `40.000 * 8 = 320.000 byte`
- Bộ nhớ `40.000` node: `40.000 * 136 = 5.440.000 byte`
- Chênh lệch: `5.120.000 byte = 5000 KiB (xấp xỉ 4.88 MiB)`

Node tốn nhiều bộ nhớ hơn ô list vì ngoài giá trị còn có object `Node`, con trỏ `next`, và dictionary `__dict__` chứa thuộc tính; ô list chủ yếu chỉ lưu con trỏ tham chiếu.

## 5. Kết luận

Danh sách liên kết đơn rõ rệt phù hợp hơn để lấy lần lượt ở đầu trong hệ thống Agribank. `remove_first` O(1) và duy trì thời gian gần tuyến tính khi n tăng. `pop(0)` của list là O(n) cho mỗi lần lấy, nên tổng thời gian tiến gần O(n²). Đổi lại, node dùng nhiều bộ nhớ hơn mỗi phần tử; với 40.000 lệnh chênh khoảng 5000 KiB, nhưng đây là chi phí bộ nhớ có thể chấp nhận so với lợi ích xử lý đầu hàng liên tục.
