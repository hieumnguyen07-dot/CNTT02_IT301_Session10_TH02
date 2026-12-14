"""Nghiệp vụ hàng chờ cuộc gọi tổng đài chăm sóc khách hàng Mobifone.

Cuộc gọi là tuple (mã, số điện thoại); gọi trước được nghe trước. Hàng chờ là LinkedQueue: danh sách liên kết đơn
có head (cuộc gọi được nhận tiếp theo), tail (cuộc gọi vừa đến) và _size. Không dùng list Python để lưu hàng chờ.
"""


class Node:
    """Nút trong danh sách liên kết đơn lưu trữ một cuộc gọi."""

    def __init__(self, value, next=None):
        self.value = value
        self.next = next


class LinkedQueue:
    """Hàng đợi: thêm ở tail, lấy ở head."""

    def __init__(self):
        self.head = None
        self.tail = None
        self._size = 0
        self.issued = 0

    def enqueue(self, value):
        """Thêm value vào cuối hàng."""
        new_node = Node(value)
        if self.tail is None:
            self.head = new_node
            self.tail = new_node
        else:
            self.tail.next = new_node
            self.tail = new_node
        self._size += 1

    def dequeue(self):
        if self.head is None:
            raise IndexError("hàng đợi rỗng")
        value = self.head.value
        self.head = self.head.next
        if self.head is None:
            self.tail = None
        self._size -= 1
        return value

    def peek(self):
        if self.head is None:
            raise IndexError("hàng đợi rỗng")
        return self.head.value

    def is_empty(self):
        return self._size == 0

    def size(self):
        return self._size


def incoming(queue, phone_text):
    clean_phone = phone_text.strip()
    if len(clean_phone) != 10 or not clean_phone.isdigit() or not clean_phone.startswith("0"):
        raise ValueError("Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0")

    current_node = queue.head
    while current_node is not None:
        if current_node.value[1] == clean_phone:
            raise ValueError(f"Số {clean_phone} đang trong hàng chờ")
        current_node = current_node.next

    queue.issued += 1
    call_code = f"CG{queue.issued:03d}"
    call_record = (call_code, clean_phone)
    queue.enqueue(call_record)
    return call_record


def answer(queue):
    if queue.is_empty():
        raise ValueError("Không có cuộc gọi đang chờ")
    return queue.dequeue()


def make_queue():
    queue = LinkedQueue()
    for phone in ["0901234567", "0912000111", "0388765432"]:
        incoming(queue, phone)
    return queue


def waiting(queue):
    result, current = [], queue.head
    while current is not None:
        result.append(current.value)
        current = current.next
    return result
