"""Phát hiện nhiều tài khoản khách hàng Xanh SM dùng chung một thiết bị (dấu hiệu lạm dụng khuyến mãi)."""


def shared_devices(logins, limit):
    """Dict thiết bị -> list tài khoản khác nhau (thứ tự gặp lần đầu), chỉ gồm thiết bị có ít nhất limit tài khoản."""
    # Kiểm tra ngưỡng ngay đầu hàm
    if limit < 2:
        raise ValueError("Ngưỡng phải từ 2 trở lên")

    accounts_of = {}
    seen_pairs = set()

    for account, device in logins:
        # Chuẩn hóa mã tài khoản và mã thiết bị
        account = account.strip().upper()
        device = device.strip().upper()

        # Tạo tuple để kiểm tra cặp đã xuất hiện chưa
        pair = (account, device)

        if pair not in seen_pairs:
            seen_pairs.add(pair)

            # Nếu thiết bị chưa có trong dict thì tạo list mới
            accounts_of.setdefault(device, []).append(account)

    # Chỉ giữ lại thiết bị có số tài khoản >= limit
    result = {
        device: accounts
        for device, accounts in accounts_of.items()
        if len(accounts) >= limit
    }
    return result


def suspicious_accounts(logins, limit):
    """List tài khoản (không trùng, thứ tự gặp lần đầu trong kết quả shared_devices) cần khóa khuyến mãi."""
    devices = shared_devices(logins, limit)
    result = []
    seen_accounts = set()
    for accounts in devices.values():
        for account in accounts:

            # Một tài khoản chỉ được thêm một lần
            if account not in seen_accounts:
                seen_accounts.add(account)
                result.append(account)
    return result


def alert_lines(logins, limit):
    """Các dòng cảnh báo gửi nhóm chống gian lận."""
    devices = shared_devices(logins, limit)

    # Không có thiết bị đáng ngờ
    if not devices:
        return ["Không có thiết bị đáng ngờ"]
    result = []
    for device, accounts in devices.items():
        line = (
            f"Thiết bị {device}: "
            f"{len(accounts)} tài khoản "
            f"({', '.join(accounts)})"
        )
        result.append(line)
    return result


if __name__ == "__main__":
    logins = [("KH001", "dev-a1"), ("KH002", "DEV-B7"), ("KH003", "DEV-A1"), ("KH001", "DEV-A1"),
              ("KH004", "DEV-A1 "), ("KH005", "DEV-C3"), ("KH002", "DEV-C3"), ("kh006", "DEV-B7"), ("KH005", "DEV-B7")]
    for line in alert_lines(logins, 3):
        print(line)
    print("Khóa khuyến mãi (ngưỡng 2):", suspicious_accounts(logins, 2))
    try:
        shared_devices(logins, 1)
    except ValueError as error:
        print("Ngưỡng 1:", error)