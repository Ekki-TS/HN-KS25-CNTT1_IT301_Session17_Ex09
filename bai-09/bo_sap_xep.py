"""Bộ sắp xếp kết quả tìm chuyến của FUTA: Merge sort ổn định tự viết."""

CRITERIA = {"giá tăng": 2, "giờ sớm": 1, "đánh giá cao": 3}


def normalize(text):
    """Có sẵn. Bỏ khoảng trắng hai đầu, đổi sang chữ thường."""
    return text.strip().lower()


def merge_sort_by(items, key):
    """Trả list mới gồm các phần tử của items xếp tăng theo key(phần tử); ổn định; không sửa items."""
    if len(items) <= 1:
        return list(items)

    mid = len(items) // 2
    left = merge_sort_by(items[:mid], key)
    right = merge_sort_by(items[mid:], key)

    merged = []
    i = 0
    j = 0
    while i < len(left) and j < len(right):
        # Dùng <= để khi khóa bằng nhau luôn chọn phần tử bên trái (đến trước), bảo đảm tính ổn định.
        if key(left[i]) <= key(right[j]):
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1

    if i < len(left):
        merged.extend(left[i:])
    if j < len(right):
        merged.extend(right[j:])
    return merged


def sort_trips(trips, criterion):
    """Xếp list chuyến (mã, giờ, giá, đánh giá) theo tiêu chí; trả list mới hoặc chuỗi thông báo lỗi."""
    clean_criterion = normalize(criterion)
    if clean_criterion not in CRITERIA:
        return f"Tiêu chí không hợp lệ: {clean_criterion}"

    col = CRITERIA[clean_criterion]
    if clean_criterion == "đánh giá cao":
        # Đổi dấu điểm để xếp giảm dần mà vẫn giữ nguyên thứ tự các chuyến bằng điểm (ổn định).
        return merge_sort_by(trips, lambda trip: -trip[col])
    return merge_sort_by(trips, lambda trip: trip[col])


def summary(trips, criterion):
    """Dòng hiển thị: "giá tăng: FT101, FT103, ..." hoặc thông báo lỗi; list rỗng in "Không có chuyến"."""
    clean_criterion = normalize(criterion)
    if clean_criterion not in CRITERIA:
        return f"Tiêu chí không hợp lệ: {clean_criterion}"
    if not trips:
        return "Không có chuyến"

    ranked = sort_trips(trips, clean_criterion)
    return f"{clean_criterion}: {', '.join(trip[0] for trip in ranked)}"


if __name__ == "__main__":
    trips = [("FT105", "13:00", 290, 4.6), ("FT101", "05:30", 250, 4.8), ("FT108", "06:30", 290, 4.9),
             ("FT103", "09:15", 250, 4.6), ("FT102", "07:00", 310, 4.8), ("FT110", "10:00", 275, 4.6)]
    for criterion in ("giá tăng", "  Giờ Sớm ", "đánh giá cao", "mới nhất"):
        print(summary(trips, criterion))
    print(summary([], "giá tăng"))
    print("List gốc:", ", ".join(t[0] for t in trips))
