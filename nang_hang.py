"""Danh sách chờ nâng hạng ghế của Vietnam Airlines: xếp ưu tiên theo nhiều tiêu chí bằng một khóa tuple."""

TIERS = ("Bạch kim", "Vàng", "Titan", "Bạc", "Thường")  # thứ tự ưu tiên giảm dần
TIER_RANK = {name: k for k, name in enumerate(TIERS)}    # Bạch kim -> 0, ..., Thường -> 4


def make_waitlist():
    """Có sẵn. Dữ liệu mẫu: list (mã, tên, hạng thẻ, điểm tích lũy, giờ check-in) theo thứ tự đăng ký chờ."""
    return [("VN1001", "An", "Bạc", 52000, "06:40"), ("VN1002", "Bình", "Vàng", 88000, "06:55"),
            ("VN1003", "Chi", "Bạch kim", 150000, "07:20"), ("VN1004", "Dũng", "Vàng", 88000, "06:30"),
            ("VN1005", "Giang", "Titan", 61000, "06:10"), ("VN1006", "Hà", "Thường", 0, "06:05"),
            ("VN1007", "Khánh", "Vàng", 120000, "07:05")]


def check_tier(text):
    """Chuẩn hóa hạng thẻ (không phân biệt hoa thường, bỏ khoảng trắng thừa); trả tên đúng trong TIERS."""
    normalized = " ".join(text.strip().split()).casefold()
    for tier in TIERS:
        if tier.casefold() == normalized:
            return tier
    raise ValueError("Hạng thẻ phải là một trong: Bạch kim, Vàng, Titan, Bạc, Thường")


def _check_code(code):
    """Kiểm tra mã hành khách dạng VN + 4 chữ số, trả mã in hoa."""
    normalized = code.strip().upper()
    if len(normalized) != 6 or not normalized.startswith("VN") or not normalized[2:].isdigit():
        raise ValueError("Mã hành khách phải có dạng VN và 4 chữ số")
    return normalized


def _check_points(points_text):
    """Kiểm tra điểm tích lũy là số nguyên từ 0 đến 10000000."""
    raw = str(points_text).strip()
    if not raw.isdigit():
        raise ValueError("Điểm tích lũy phải là số nguyên từ 0 đến 10000000")
    points = int(raw)
    if points < 0 or points > 10000000:
        raise ValueError("Điểm tích lũy phải là số nguyên từ 0 đến 10000000")
    return points


def _check_time(time_text):
    """Kiểm tra giờ check-in dạng HH:MM hợp lệ."""
    t = time_text.strip()
    if not (len(t) == 5 and t[2] == ":" and t[:2].isdigit() and t[3:].isdigit()):
        raise ValueError("Giờ check-in phải có dạng HH:MM")
    hour = int(t[:2])
    minute = int(t[3:])
    if hour > 23 or minute > 59:
        raise ValueError("Giờ check-in phải có dạng HH:MM")
    return t


def add_passenger(waitlist, code, name, tier_text, points_text, time_text):
    """Thêm hành khách vào cuối danh sách chờ; trả mã. Kiểm tra theo thứ tự: mã, trùng mã, tên, hạng, điểm, giờ."""
    normalized_code = _check_code(code)

    # Kiểm tra trùng mã trước khi kiểm tra các trường sau.
    for existing_code, *_ in waitlist:
        if existing_code == normalized_code:
            raise ValueError(f"Hành khách đã trong danh sách chờ: {normalized_code}")

    cleaned_name = name.strip()
    if not cleaned_name:
        raise ValueError("Tên hành khách không được để trống")

    tier = check_tier(tier_text)
    points = _check_points(points_text)
    checkin_time = _check_time(time_text)

    waitlist.append((normalized_code, cleaned_name, tier, points, checkin_time))
    return normalized_code


def priority_list(waitlist):
    """List MỚI theo thứ tự ưu tiên: hạng thẻ cao trước, điểm cao trước, check-in sớm trước, mã nhỏ trước.

    Một lần sorted với khóa tuple; hạng thẻ so bằng TIER_RANK, không so chuỗi tên hạng; không sửa waitlist.
    """
    return sorted(waitlist, key=lambda row: (TIER_RANK[row[2]], -row[3], row[4], row[0]))


def upgrade(waitlist, seats_text):
    """Cấp k ghế hạng Thương gia cho k người đầu danh sách ưu tiên: xóa họ khỏi waitlist, trả list người được cấp."""
    total = len(waitlist)
    if total == 0:
        raise ValueError("Danh sách chờ đang trống")

    raw = str(seats_text).strip()
    if not raw.isdigit():
        raise ValueError(f"Số ghế phải từ 1 đến {total}")
    seats = int(raw)
    if seats < 1 or seats > total:
        raise ValueError(f"Số ghế phải từ 1 đến {total}")

    ranked = priority_list(waitlist)
    upgraded = ranked[:seats]
    upgraded_codes = {row[0] for row in upgraded}

    # Giữ nguyên thứ tự đăng ký ban đầu cho những người còn lại.
    remaining = [row for row in waitlist if row[0] not in upgraded_codes]
    waitlist[:] = remaining
    return upgraded