"""Nghiệp vụ đối soát giao dịch cuối ngày giữa VNPAY và ngân hàng."""
import timeit

SAMPLE_SYSTEM = [["VP1001", 150000], ["VP1002", 2300000], ["VP1003", 89000], ["VP1005", 560000], ["VP1006", 1200000]]
SAMPLE_BANK = [["VP1006", 1200000], ["VP1001", 150000], ["VP1003", 98000], ["VP1004", 45000], ["VP1002", 2300000]]


def make_books():
    """Có sẵn. Trả về bản sao hai sổ."""
    return [tx[:] for tx in SAMPLE_SYSTEM], [tx[:] for tx in SAMPLE_BANK]


def make_big_books(n):
    """Có sẵn. Tạo hai sổ giả lập để đo hiệu năng."""
    system = [[f"VP{(k * 7919) % (n + 17):07d}", 10000 + k] for k in range(n)]
    bank = [[code, amount + (1 if k % 97 == 0 else 0)] for k, (code, amount) in enumerate(system) if k % 50]
    bank.reverse()
    return system, bank


def money(amount):
    """Định dạng tiền, ví dụ 2300000 -> 2.300.000đ."""
    return f"{amount:,}".replace(",", ".") + "đ"


def add_tx(book, code_text, amount_text):
    """Thêm giao dịch; dữ liệu sai raise ValueError và không làm đổi sổ."""
    code = code_text.strip().upper()
    if len(code) < 6 or not code.startswith("VP") or not code[2:].isdigit():
        raise ValueError("Mã giao dịch phải gồm VP và 4 chữ số trở lên")
    for tx in book:
        if tx[0] == code:
            raise ValueError(f"Mã {code} đã có trong sổ")
    amount_text = amount_text.strip()
    if not amount_text.isdigit():
        raise ValueError("Số tiền phải là số nguyên dương")
    amount = int(amount_text)
    if amount <= 0:
        raise ValueError("Số tiền phải là số nguyên dương")
    tx = [code, amount]
    book.append(tx)
    return tx


def summary(book):
    """Trả về số giao dịch và tổng tiền."""
    total = 0
    for tx in book:
        total += tx[1]
    return len(book), total


def reconcile_v1(system, bank):
    """Đối soát bằng tìm kiếm tuần tự lồng nhau, không sửa hai sổ."""
    only_system = []
    only_bank = []
    different_amount = []
    for system_tx in system:
        found = False
        for bank_tx in bank:
            if system_tx[0] == bank_tx[0]:
                found = True
                if system_tx[1] != bank_tx[1]:
                    different_amount.append((system_tx[0], system_tx[1], bank_tx[1]))
                break
        if not found:
            only_system.append(system_tx[0])
    for bank_tx in bank:
        found = False
        for system_tx in system:
            if bank_tx[0] == system_tx[0]:
                found = True
                break
        if not found:
            only_bank.append(bank_tx[0])
    only_system.sort()
    only_bank.sort()
    different_amount.sort(key=lambda item: item[0])
    return only_system, only_bank, different_amount


def reconcile_v2(system, bank):
    """Đối soát bằng bản sao đã sắp xếp và hai con trỏ, không sửa hai sổ."""
    system_sorted = [tx[:] for tx in system]
    bank_sorted = [tx[:] for tx in bank]
    system_sorted.sort(key=lambda tx: tx[0])
    bank_sorted.sort(key=lambda tx: tx[0])
    only_system = []
    only_bank = []
    different_amount = []
    i = 0
    j = 0
    while i < len(system_sorted) and j < len(bank_sorted):
        system_tx = system_sorted[i]
        bank_tx = bank_sorted[j]
        if system_tx[0] < bank_tx[0]:
            only_system.append(system_tx[0])
            i += 1
        elif system_tx[0] > bank_tx[0]:
            only_bank.append(bank_tx[0])
            j += 1
        else:
            if system_tx[1] != bank_tx[1]:
                different_amount.append((system_tx[0], system_tx[1], bank_tx[1]))
            i += 1
            j += 1
    while i < len(system_sorted):
        only_system.append(system_sorted[i][0])
        i += 1
    while j < len(bank_sorted):
        only_bank.append(bank_sorted[j][0])
        j += 1
    return only_system, only_bank, different_amount


def benchmark(sizes, number=1):
    """Đo thời gian mỗi giải pháp bằng timeit, trả về thời gian ms."""
    rows = []
    for n in sizes:
        system, bank = make_big_books(n)
        time_v1 = timeit.timeit(lambda: reconcile_v1(system, bank), number=number) * 1000 / number
        time_v2 = timeit.timeit(lambda: reconcile_v2(system, bank), number=number) * 1000 / number
        rows.append((n, time_v1, time_v2))
    return rows
