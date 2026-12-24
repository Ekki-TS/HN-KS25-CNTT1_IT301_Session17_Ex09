# Phân tích và thiết kế: bộ sắp xếp kết quả tìm chuyến

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `merge_sort_by` | `items` (`list`), `key` (hàm lấy khóa so sánh) | List **mới** xếp tăng theo `key(x)`, giữ thứ tự tương đối khi `key` bằng nhau | `items` rỗng hoặc 1 phần tử trả list mới tương ứng; không làm thay đổi `items` gốc (Bẫy 3, 4) |
| `sort_trips` | `trips` (`list[tuple]`), `criterion` (`str`) | List chuyến **mới** xếp theo tiêu chí (`giá tăng`, `giờ sớm`, `đánh giá cao`) | Tiêu chí khác hoa/thường/khoảng trắng được chuẩn hóa (Bẫy 1); tiêu chí sai trả `"Tiêu chí không hợp lệ: <tiêu chí chuẩn hóa>"`; bằng nhau giữ thứ tự mở bán (Bẫy 2); 20.000 chuyến `< 2s` (Bẫy 5) |
| `summary` | `trips` (`list[tuple]`), `criterion` (`str`) | `"<tiêu chí chuẩn hóa>: <mã 1>, <mã 2>, ..."` | Tiêu chí sai trả `"Tiêu chí không hợp lệ: <tiêu chí chuẩn hóa>"`; `trips` rỗng trả `"Không có chuyến"` (Bẫy 4) |

---

## 2. Giải thuật `merge_sort_by` và lưu đồ

### Các bước thực hiện
- **B1 (Điều kiện dừng)**: Nếu `len(items) <= 1`, trả về bản sao `list(items)`.
- **B2 (Chia đôi)**: Tính `mid = len(items) // 2`. Gọi đệ quy `left = merge_sort_by(items[:mid], key)` và `right = merge_sort_by(items[mid:], key)`.
- **B3 (Trộn hai nửa đã xếp)**: Khởi tạo `merged = []`, `i = 0`, `j = 0`. Trong khi `i < len(left)` và `j < len(right)`:
  - Nếu `key(left[i]) <= key(right[j])`: thêm `left[i]` vào `merged`, tăng `i += 1`.
  - Ngược lại: thêm `right[j]` vào `merged`, tăng `j += 1`.
- **B4 (Ghép phần dư)**: Nối phần còn lại của `left[i:]` hoặc `right[j:]` vào `merged` và trả về `merged`.

### Dòng bảo đảm tính ổn định
Dòng **`if key(left[i]) <= key(right[j]):`** (dấu **`<=`** thay vì `<`) bảo đảm tính ổn định: khi hai phần tử có cùng giá trị khóa (`key(left[i]) == key(right[j])`), phần tử ở nửa trái (`left[i]`, vốn xuất hiện trước trong danh sách ban đầu) luôn được chọn đưa vào `merged` trước.

### Lưu đồ
```text
[merge_sort_by(items, key)]
        │
        ▼
  [len(items) <= 1?] ──(Đúng)──► [Trả về list(items)]
        │ (Sai)
        ▼
  [Chia đôi tại mid = len // 2]
        │
        ├──► left = merge_sort_by(items[:mid], key)
        └──► right = merge_sort_by(items[mid:], key)
        │
        ▼
  [Trộn left và right: ưu tiên left[i] nếu key(left[i]) <= key(right[j])]
        │
        ▼
  [Nối phần còn dư -> Trả về merged]
```

---

## 3. Chiều giảm mà vẫn ổn định

Để xếp `"đánh giá cao"` theo chiều giảm mà vẫn giữ đúng thứ tự mở bán cho các chuyến bằng điểm:
- **Cách 1 (Đổi dấu khóa — Đã chọn)**: Truyền `key = lambda trip: -trip[3]` vào `merge_sort_by`. Vì số đối đảo ngược thứ tự lớn/nhỏ (`4.9 -> -4.9 < -4.8 < -4.6`), `merge_sort_by` vẫn xếp tăng theo `-rating` và vẫn ưu tiên phần tử đến trước khi `-rating` bằng nhau.
- **Cách 2 (Xếp tăng rồi đảo ngược — Sai yêu cầu ổn định)**: Xếp tăng theo `trip[3]` rồi đảo ngược toàn bộ danh sách kết quả sẽ làm đảo ngược luôn cả thứ tự các chuyến có cùng điểm.

### Chạy tay trên 3 chuyến có cùng `4.6` điểm (thứ tự mở bán: `FT105`, `FT103`, `FT110`)
- **Cách đổi dấu khóa (`-4.6`)**: Khi trộn, `-4.6 <= -4.6` luôn chọn phần tử bên trái trước → kết quả giữ nguyên **`FT105, FT103, FT110`**.
- **Cách xếp tăng rồi đảo ngược**: Xếp tăng cho `FT105, FT103, FT110`, nhưng sau khi đảo ngược lại thành **`FT110, FT103, FT105`** (sai thứ tự mở bán!).

---

## 4. Cây chia và các lần trộn (`giá tăng`)

Dữ liệu đầu vào (viết tắt `Mã(giá)`): `[FT105(290), FT101(250), FT108(290), FT103(250), FT102(310), FT110(275)]`.

```text
CÂY CHIA:
                    [FT105(290), FT101(250), FT108(290), FT103(250), FT102(310), FT110(275)]
                                   /                                        \
          [FT105(290), FT101(250), FT108(290)]             [FT103(250), FT102(310), FT110(275)]
                /                    \                           /                    \
        [FT105(290)]      [FT101(250), FT108(290)]       [FT103(250)]      [FT102(310), FT110(275)]
                               /            \                                   /            \
                        [FT101(250)]    [FT108(290)]                     [FT102(310)]    [FT110(275)]

CÁC LẦN TRỘN (từ dưới lên):
1. Trộn [FT101(250)] + [FT108(290)]        -> [FT101(250), FT108(290)]
2. Trộn [FT105(290)] + [FT101(250), FT108(290)]
   (250 < 290; sau đó 290 <= 290 giữ FT105 trước FT108)
                                           -> [FT101(250), FT105(290), FT108(290)]
3. Trộn [FT102(310)] + [FT110(275)]        -> [FT110(275), FT102(310)]
4. Trộn [FT103(250)] + [FT110(275), FT102(310)]
                                           -> [FT103(250), FT110(275), FT102(310)]
5. Trộn cuối [FT101(250), FT105(290), FT108(290)] + [FT103(250), FT110(275), FT102(310)]
   - 250 <= 250: chọn FT101 trước FT103
   - 250 < 290: chọn FT103
   - 275 < 290: chọn FT110
   - 290 < 310: chọn FT105, rồi FT108
   - Còn lại: FT102
   Kết quả cuối: [FT101(250), FT103(250), FT110(275), FT105(290), FT108(290), FT102(310)]
```

---

## 5. Bộ dữ liệu thử

| Bẫy | Đầu vào | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|---|
| Bẫy 1 (tiêu chí khác kiểu / sai) | `summary(TRIPS, "  GIÁ TĂNG ")`, `sort_trips(TRIPS, " Rẻ ")` | `"giá tăng: FT101, FT103, FT110, FT105, FT108, FT102"` và `"Tiêu chí không hợp lệ: rẻ"` | Khớp đúng (`test_tieu_chi_khac_kieu_va_sai`) |
| Bẫy 2 (cùng giá & cùng điểm giảm dần) | `summary(TRIPS, "giá tăng")`, `summary(TRIPS, "đánh giá cao")` | `FT105` trước `FT108` (cùng 290); `FT105, FT103, FT110` (cùng 4.6) | Khớp đúng (`test_ba_tieu_chi`) |
| Bẫy 3 (không sửa list gốc) | `ranked = sort_trips(trips, "giá tăng")` | `trips == TRIPS` và `ranked is not trips` | Khớp đúng (`test_on_dinh_va_khong_sua_dau_vao`) |
| Bẫy 4 (rỗng & 1 chuyến) | `summary([], "giờ sớm")`, `sort_trips([TRIPS[0]], "đánh giá cao")` | `"Không có chuyến"` và `[TRIPS[0]]` | Khớp đúng (`test_rong_va_mot_chuyen`) |
| Bẫy 5 (20.000 chuyến) | `sort_trips(trips_20k, "giá tăng")` | Xong trong `< 2` giây, khớp `sorted` | Toàn bộ 5 test `pytest -q` chạy xong trong `0.23s` |
| Kịch bản tổng hợp | `python bo_sap_xep.py` | In đúng 6 dòng như đề | Khớp đúng từng ký tự |

---

## 6. Độ phức tạp

- **Thời gian**: $O(n \log n)$ trong mọi trường hợp (tốt nhất, trung bình, xấu nhất), vì cây chia luôn có chiều cao $\lceil \log_2 n \rceil$ và mỗi tầng trộn duyệt qua tổng cộng $n$ phần tử.
- **Bộ nhớ phụ**: $O(n)$ do tạo các danh sách con `left`, `right` và danh sách kết quả `merged` trong quá trình trộn (ngăn xếp đệ quy tốn thêm $O(\log n)$, không đáng kể so với $O(n)$).
- **Ước lượng số phép so sánh với $n = 20.000$**:
  - **Merge sort**: khoảng $n \log_2 n \approx 20.000 \times 14{,}29 \approx \mathbf{285.800}$ phép so sánh (hoàn thành dưới `0.23s` trên Python 3.14.5).
  - **Insertion sort (trường hợp xấu nhất)**: $\frac{n(n - 1)}{2} = \frac{20.000 \times 19.999}{2} \approx \mathbf{199.990.000}$ phép so sánh — nhiều hơn khoảng **700 lần** so với Merge sort, khiến màn hình bị treo nhiều giây.
