"""Nghiệp vụ lệnh chuyển tiền chờ xử lý tại Agribank.

Lệnh là tuple (mã lệnh, số tài khoản nhận, số tiền). Lệnh được xử lý theo thứ tự nhập: lấy ở head, nhập ở tail.
Danh sách lệnh là danh sách liên kết đơn có head, tail, size. Không dùng list Python để lưu danh sách lệnh.
"""
import sys
import timeit


class Node:
    def __init__(self, value, next=None):
        self.value = value
        self.next = next


class OrderLine:
    """Danh sách liên kết đơn có head, tail, size; issued là số lệnh đã cấp mã."""

    def __init__(self):
        self.head = None
        self.tail = None
        self.size = 0
        self.issued = 0

    def add_last(self, value):
        """Thêm value sau tail, tăng size."""
        new_node = Node(value)
        if self.head is None:
            self.head = self.tail = new_node
        else:
            self.tail.next = new_node
            self.tail = new_node
        self.size += 1

    def remove_first(self):
        """Lấy và trả về giá trị ở head, giảm size; rỗng báo IndexError("danh sách rỗng, không có phần tử để lấy")."""
        if self.size == 0:
            raise IndexError("danh sách rỗng, không có phần tử để lấy")

        current = self.head
        self.head = current.next
        self.size -= 1
        if self.head is None:
            self.tail = None
        current.next = None
        return current.value
       

def money(value):
    """Có sẵn. 2500000 -> "2.500.000đ"."""
    return f"{value:,}".replace(",", ".") + "đ"


def submit(line, account_text, amount_text):
    """Nhập lệnh: tài khoản đủ 13 chữ số, số tiền là số nguyên 10.000 đến 500.000.000. Mã lệnh "LC" + số lệnh đã cấp (4 chữ số).
    Lỗi: "Số tài khoản phải gồm 13 chữ số", "Số tiền phải là số nguyên từ 10.000 đến 500.000.000". Trả về lệnh vừa nhập."""
    account = str(account_text).strip()
    if len(account) != 13 or not account.isdigit():
        raise ValueError("Số tài khoản phải gồm 13 chữ số")

    amount_text = str(amount_text).strip()
    try:
        amount = int(amount_text)
    except (TypeError, ValueError):
        raise ValueError("Số tiền phải là số nguyên từ 10.000 đến 500.000.000")

    if amount < 10000 or amount > 500000000:
        raise ValueError("Số tiền phải là số nguyên từ 10.000 đến 500.000.000")

    line.issued += 1
    value = (f"LC{line.issued:04d}", account, amount)
    line.add_last(value)
    return value


def make_line():
    """Có sẵn. Danh sách mẫu 4 lệnh."""
    line = OrderLine()
    for account, amount in [("1500201234567", "2500000"), ("3100205551234", "15000000"),
                            ("1500209876543", "750000"), ("5400201112223", "120000000")]:
        submit(line, account, amount)
    return line


def pending_total(line):
    """Tổng số tiền các lệnh đang chờ, duyệt từ head."""
    total = 0
    current = line.head
    while current is not None:
        total += current.value[2]
        current = current.next
    return total


def process(line, k_text):
    """Xử lý tối đa k lệnh (k nguyên dương) theo thứ tự, trả về list lệnh đã xử lý.
    Lỗi: "Số lệnh phải là số nguyên dương"; không còn lệnh: "Không có lệnh chờ xử lý"."""
    try:
        k = int(str(k_text).strip())
    except (TypeError, ValueError):
        raise ValueError("Số lệnh phải là số nguyên dương")
    if k <= 0:
        raise ValueError("Số lệnh phải là số nguyên dương")
    if line.size == 0:
        raise ValueError("Không có lệnh chờ xử lý")

    removed = []
    for _ in range(min(k, line.size)):
        removed.append(line.remove_first())
    return removed


def bench_drain(sizes, number=1):
    """Với từng n: dựng sẵn list và OrderLine n phần tử (không tính giờ), đo (ms) lấy hết từ đầu bằng pop(0) và bằng remove_first.
    Trả về list bộ (n, ms list, ms danh sách liên kết)."""
    rows = []
    for n in sizes:
        values = list(range(n))
        line = OrderLine()
        for value in values:
            line.add_last(value)

        def drain_list():
            while values:
                values.pop(0)

        def drain_line():
            while line.size:
                line.remove_first()

        list_ms = timeit.timeit(drain_list, number=number) * 1000
        line_ms = timeit.timeit(drain_line, number=number) * 1000
        rows.append((n, list_ms, line_ms))
    return rows


def memory_per_item():
    """Byte cho mỗi phần tử: list = (getsizeof([0] * 1000) - getsizeof([])) / 1000; node = getsizeof(Node(0)) + getsizeof(Node(0).__dict__).
    Không tính bộ nhớ của chính giá trị. Trả về (byte mỗi ô list, byte mỗi node)."""
    slot = (sys.getsizeof([0] * 1000) - sys.getsizeof([])) / 1000
    sample = Node(0)
    node = sys.getsizeof(sample) + sys.getsizeof(sample.__dict__)
    return slot, node
