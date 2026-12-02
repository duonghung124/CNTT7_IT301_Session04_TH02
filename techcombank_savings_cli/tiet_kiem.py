"""Module nghiệp vụ cho ứng dụng Techcombank Savings CLI."""

MAX_MONTHS = 600
MAX_YEARS = 50


def parse_money(text: str) -> int:
    """Chuyển chuỗi tiền nhập vào thành số nguyên dương (đồng)."""
    cleaned = text.strip().replace(".", "").replace(",", "").replace(" ", "")
    if not cleaned.isdigit():
        raise ValueError("Số tiền phải là số nguyên dương.")
    amount = int(cleaned)
    if amount <= 0:
        raise ValueError("Số tiền phải lớn hơn 0.")
    return amount


def parse_rate(text: str) -> int:
    """Chuyển chuỗi lãi suất (%/năm) thành điểm cơ bản (bps, 1% = 100 bps)."""
    cleaned = text.strip().replace(",", ".")
    try:
        rate_percent = float(cleaned)
    except ValueError as exc:
        raise ValueError("Lãi suất phải là một số hợp lệ.") from exc
    if rate_percent < 0:
        raise ValueError("Lãi suất không được âm.")
    return round(rate_percent * 100)


def format_money(amount: int) -> str:
    """Định dạng số tiền theo chuẩn dấu chấm ngăn cách hàng nghìn, kèm 'đ'."""
    return f"{amount:,}".replace(",", ".") + "đ"


def monthly_interest(balance: int, rate_bps: int) -> int:
    """Tính tiền lãi một tháng (số nguyên, đồng)."""
    return balance * rate_bps // 120000


def balance_after(principal: int, rate_bps: int, months: int) -> int:
    """Tính số dư sau `months` tháng bằng đệ quy (không vòng lặp)."""
    if months < 0 or months > MAX_MONTHS:
        raise ValueError(f"Số tháng phải từ 1 đến {MAX_MONTHS}.")
    # Trường hợp cơ sở: hết tháng cần tính
    if months == 0:
        return principal
    # Bước đệ quy: cộng lãi tháng hiện tại và giảm số tháng còn lại
    interest = monthly_interest(principal, rate_bps)
    return balance_after(principal + interest, rate_bps, months - 1)


def months_to_reach(
    principal: int,
    rate_bps: int,
    target: int,
    elapsed: int = 0,
) -> int:
    """Tính số tháng cần thiết để đạt `target` bằng đệ quy (không vòng lặp)."""
    # Bẫy 3 & trường hợp cơ sở: đã đạt mục tiêu
    if principal >= target:
        return elapsed
    # Bẫy 2: vượt quá giới hạn 600 tháng
    if elapsed >= MAX_MONTHS:
        raise ValueError("Cần hơn 600 tháng để đạt mục tiêu")
    # Bẫy 1: lãi một tháng bằng 0 -> số dư không tăng
    interest = monthly_interest(principal, rate_bps)
    if interest == 0:
        raise ValueError("Số dư không tăng, không bao giờ đạt mục tiêu")
    # Bước đệ quy: tiến sang tháng tiếp theo
    return months_to_reach(principal + interest, rate_bps, target, elapsed + 1)


def yearly_table(principal: int, rate_bps: int, years: int) -> list[int]:
    """Trả về danh sách số dư cuối mỗi năm (1..years) bằng đệ quy."""
    if years < 0 or years > MAX_YEARS:
        raise ValueError(f"Số năm phải từ 1 đến {MAX_YEARS}.")
    # Trường hợp cơ sở
    if years == 0:
        return []
    # Bước đệ quy: tính số dư sau 12 tháng rồi nối với các năm còn lại
    end_of_year_balance = balance_after(principal, rate_bps, 12)
    return [end_of_year_balance] + yearly_table(
        end_of_year_balance, rate_bps, years - 1
    )
