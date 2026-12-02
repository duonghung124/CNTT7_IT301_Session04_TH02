"""Chương trình giao diện dòng lệnh Techcombank Savings CLI."""

from tiet_kiem import (
    MAX_MONTHS,
    MAX_YEARS,
    balance_after,
    format_money,
    months_to_reach,
    parse_money,
    parse_rate,
    yearly_table,
)


def print_menu() -> None:
    """In menu chính của chương trình."""
    print("===== TECHCOMBANK - TIẾT KIỆM TÍCH LŨY =====")
    print("1. Nhập tiền gửi và lãi suất")
    print("2. Số dư sau n tháng")
    print("3. Số tháng để đạt mục tiêu")
    print("4. Bảng số dư cuối mỗi năm")
    print("5. Thoát")


def parse_positive_int(text: str, min_val: int, max_val: int, label: str) -> int:
    """Kiểm tra và chuyển chuỗi thành số nguyên trong đoạn [min_val, max_val]."""
    cleaned = text.strip()
    if not cleaned.lstrip("-").isdigit():
        raise ValueError(f"{label} phải là số nguyên.")
    value = int(cleaned)
    if value < min_val or value > max_val:
        raise ValueError(f"{label} phải từ {min_val} đến {max_val}.")
    return value


def main() -> None:
    """Vòng lặp điều khiển chính của ứng dụng."""
    principal: int | None = None
    rate_bps: int | None = None

    while True:
        print_menu()
        choice = input("Chọn chức năng (1-5): ").strip()

        if choice == "1":
            try:
                raw_money = input("Tiền gửi (đồng): ")
                new_principal = parse_money(raw_money)
                raw_rate = input("Lãi suất (%/năm): ")
                new_rate_bps = parse_rate(raw_rate)
            except ValueError as err:
                print(f"Lỗi: {err}")
            else:
                principal = new_principal
                rate_bps = new_rate_bps
                print(
                    f"Đã lưu: gửi {format_money(principal)}, "
                    f"lãi {rate_bps / 100:.2f}%/năm."
                )

        elif choice in {"2", "3", "4"}:
            if principal is None or rate_bps is None:
                print("Chưa nhập tiền gửi và lãi suất (chức năng 1).")
                print()
                continue

            if choice == "2":
                try:
                    raw_months = input("Số tháng: ")
                    months = parse_positive_int(
                        raw_months, 1, MAX_MONTHS, "Số tháng"
                    )
                    result = balance_after(principal, rate_bps, months)
                except ValueError as err:
                    print(f"Lỗi: {err}")
                else:
                    print(f"Sau {months} tháng: {format_money(result)}")

            elif choice == "3":
                try:
                    raw_target = input("Số tiền mục tiêu (đồng): ")
                    target = parse_money(raw_target)
                    needed_months = months_to_reach(principal, rate_bps, target)
                except ValueError as err:
                    print(f"Lỗi: {err}")
                else:
                    print(
                        f"Cần {needed_months} tháng để đạt {format_money(target)}."
                    )

            elif choice == "4":
                try:
                    raw_years = input("Số năm: ")
                    years = parse_positive_int(raw_years, 1, MAX_YEARS, "Số năm")
                    balances = yearly_table(principal, rate_bps, years)
                except ValueError as err:
                    print(f"Lỗi: {err}")
                else:
                    for year_idx, bal in enumerate(balances, start=1):
                        print(f"Năm {year_idx}: {format_money(bal)}")

        elif choice == "5":
            break

        else:
            print("Lỗi: Lựa chọn không hợp lệ (chọn 1-5).")

        print()


if __name__ == "__main__":
    main()
