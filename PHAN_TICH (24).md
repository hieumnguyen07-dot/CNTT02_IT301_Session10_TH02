# Phân tích và thiết kế: tổng đài Mobifone

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| **Chọn menu** | Lựa chọn chức năng (str, nhập từ bàn phím, kỳ vọng "1"–"5") | Chuyển sang thực thi chức năng tương ứng (1 đến 5) | Nhập ký tự khác "1"–"5" hoặc chuỗi rỗng: Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5. |
| **1. Xem hàng chờ** | Chọn "1" (str) | Danh sách từng cuộc gọi theo thứ tự từ đầu hàng (1. CGxxx \| 0xxxxxxxxx) và dòng tổng kết: Đang chờ: <n> cuộc gọi | Hàng chờ rỗng: Không có cuộc gọi đang chờ. |
| **2. Có cuộc gọi đến** | Chọn "2", sau đó nhập số điện thoại (str, tự động loại bỏ khoảng trắng hai đầu) | Đã xếp <mã> (<số>), vị trí <vị_trí>. (trong đó <mã> tăng liên tục CG001, CG002,... không tái sử dụng mã cũ) | • Sai định dạng (không đủ 10 chữ số, chứa ký tự không phải số, không bắt đầu bằng 0, chuỗi rỗng): Lỗi: Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0<br>• Số đang nằm trong hàng chờ gọi lại: Lỗi: Số <số> đang trong hàng chờ |
| **3. Nhận cuộc gọi** | Chọn "3" (str) | Đang nghe <mã> (<số>). (lấy cuộc gọi ở head ra khỏi hàng chờ; sau đó số này có thể gọi lại bình thường) | Hàng chờ trống: Lỗi: Không có cuộc gọi đang chờ |
| **4. Xem cuộc gọi tiếp theo** | Chọn "4" (str) | Tiếp theo: <mã> (<số>) (xem nhiều lần vẫn trả về cùng 1 cuộc gọi, kích thước hàng chờ không đổi) | Hàng chờ trống: Không có cuộc gọi đang chờ. |
| **5. Thoát** | Chọn "5" (str) | Tổng đài kết thúc ca trực. Tạm biệt! và kết thúc vòng lặp chương trình | Không có lỗi; thoát an toàn ở mọi trạng thái hàng chờ |

---

## 2. Luồng chương trình

### a. Tầng nghiệp vụ (tong_dai.py)
1. **Cấu trúc LinkedQueue**:
   * Thuộc tính: head (trỏ tới Node đầu hàng), tail (trỏ tới Node cuối hàng), _size (số phần tử hiện có), issued (tổng số mã cuộc gọi đã cấp từ đầu ca trực).
   * enqueue(value): Tạo Node(value). Nếu tail is None (hàng rỗng), gán cả head và tail trỏ tới node mới; ngược lại gắn tail.next = new_node và cập nhật tail = new_node. Tăng _size lên 1.
   * dequeue(): Nếu head is None, ném IndexError("hàng đợi rỗng"). Lưu value = head.value, dịch head = head.next. Nếu sau khi dịch head is None (vừa lấy phần tử cuối cùng), cập nhật tail = None. Giảm _size đi 1 và trả về value.
   * peek(): Nếu head is None, ném IndexError("hàng đợi rỗng"). Trả về head.value mà không thay đổi liên kết hay _size.
   * is_empty() & size(): Trả về self._size == 0 và self._size trực tiếp trong $O(1)$.
2. **Hàm incoming(queue, phone_text)**:
   * Bước 1: Chuẩn hóa chuỗi phone = phone_text.strip().
   * Bước 2: Kiểm tra len(phone) == 10, phone.isdigit(), và phone.startswith("0"). Nếu vi phạm, ném ValueError("Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0").
   * Bước 3: Duyệt từ queue.head đến None để kiểm tra trùng số điện thoại đang chờ. Nếu thấy current.value[1] == phone, ném ValueError(f"Số {phone} đang trong hàng chờ").
   * Bước 4: Tăng queue.issued += 1, định dạng mã f"CG{queue.issued:03d}", đóng gói tuple (call_id, phone), gọi queue.enqueue(...) và trả về tuple đó.
3. **Hàm answer(queue)**:
   * Kiểm tra queue.is_empty(). Nếu rỗng, ném ValueError("Không có cuộc gọi đang chờ"). Ngược lại gọi và trả về queue.dequeue().

### b. Tầng giao diện dòng lệnh (main.py)

    BẮT ĐẦU
      Khởi tạo queue = make_queue() (gồm CG001, CG002, CG003; issued = 3)
      LẶP VÔ HẠN:
        In menu chính (1..5)
        Đọc choice = input("Chọn chức năng (1-5): ").strip()
        NẾU choice == "1":
          Lấy danh sách calls = waiting(queue)
          Nếu rỗng -> in "Không có cuộc gọi đang chờ."
          Ngược lại -> duyệt in từng dòng "{i}. {mã} | {sđt}" và in "Đang chờ: {queue.size()} cuộc gọi"
        NẾU choice == "2":
          Đọc phone_input = input("Số điện thoại: ")
          TRY:
            call_id, phone = incoming(queue, phone_input)
            In "Đã xếp {call_id} ({phone}), vị trí {queue.size()}."
          EXCEPT ValueError as e:
            In "Lỗi: {e}"
        NẾU choice == "3":
          TRY:
            call_id, phone = answer(queue)
            In "Đang nghe {call_id} ({phone})."
          EXCEPT ValueError as e:
            In "Lỗi: {e}"
        NẾU choice == "4":
          Nếu queue.is_empty() -> in "Không có cuộc gọi đang chờ."
          Ngược lại -> call_id, phone = queue.peek(); in "Tiếp theo: {call_id} ({phone})"
        NẾU choice == "5":
          In "Tổng đài kết thúc ca trực. Tạm biệt!"
          THOÁT VÒNG LẶP (break)
        NGƯỢC LẠI:
          In "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
    KẾT THÚC

---

## 3. Sơ đồ head, tail

Giả sử hàng chờ ban đầu có 2 cuộc gọi CG001 và CG002 (_size = 2, issued = 2). Dưới đây là trạng thái con trỏ head và tail qua từng thao tác nhận hết cuộc gọi rồi đón cuộc gọi mới CG003:

1. **Trạng thái ban đầu (_size = 2)**:

    head ──► [ CG001 ] ──► [ CG002 ] ──► None
                              ▲
    tail ─────────────────────┘

2. **Thao tác 1: answer(queue) — Nhận CG001 (_size = 1)**:
   * head dịch sang head.next (CG002). Vì head khác None, tail giữ nguyên tại CG002.

    head ──► [ CG002 ] ──► None
                ▲
    tail ───────┘

3. **Thao tác 2: answer(queue) — Nhận CG002 (phần tử cuối cùng, _size = 0)**:
   * head dịch sang head.next tức là None.
   * Điều kiện if self.head is None: kích hoạt, ép self.tail = None để tránh con trỏ treo (dangling reference) trỏ vào node CG002 đã bị loại bỏ.

    head ──► None
    tail ──► None

4. **Thao tác 3: incoming(queue, "0866123123") — Cuộc gọi mới CG003 đến khi hàng rỗng (_size = 1)**:
   * queue.issued tăng lên 3 $\rightarrow$ tạo node [ CG003 ].
   * Vì self.tail is None, cả head và tail cùng trỏ vào node mới [ CG003 ].

    head ──► [ CG003 ] ──► None
                ▲
    tail ───────┘

---

## 4. Big-O và so với list

### a. Độ phức tạp thời gian (Big-O) các phương thức của LinkedQueue

| Phương thức | Độ phức tạp | Giải thích |
|---|---|---|
| enqueue(value) | $O(1)$ | Chỉ tạo 1 Node mới, gắn vào tail.next và cập nhật con trỏ tail, không phụ thuộc độ dài hàng đợi. |
| dequeue() | $O(1)$ | Lấy trực tiếp head.value và dịch head = head.next bằng thao tác gán tham chiếu hằng số. |
| peek() | $O(1)$ | Đọc trực tiếp head.value tại đầu danh sách. |
| is_empty() | $O(1)$ | So sánh biến đếm self._size == 0. |
| size() | $O(1)$ | Trả về trực tiếp biến đếm self._size được cập nhật sẵn sau mỗi lần enqueue/dequeue. |

*(Lưu ý: Hàm nghiệp vụ incoming() có bước kiểm tra trùng số điện thoại đang chờ nên duyệt qua các node hiện có mất $O(n)$, trong khi bản thân cấu trúc dữ liệu LinkedQueue đảm bảo mọi thao tác hàng đợi cốt lõi đều đạt $O(1)$).*

### b. Vì sao hàng đợi cần cả head và tail?
* Hàng đợi hoạt động theo nguyên tắc **FIFO (First-In, First-Out)**: lấy ra ở một đầu (head) và thêm vào ở đầu còn lại (tail).
* Nếu chỉ có head: thao tác dequeue() mất $O(1)$, nhưng khi enqueue() phải duyệt từ head đến cuối danh sách mới tìm được chỗ nối node mới $\rightarrow$ tốn $O(n)$.
* Nếu chỉ có tail: enqueue() mất $O(1)$, nhưng danh sách liên kết đơn không có con trỏ ngược về trước nên không thể cập nhật phần tử đứng thứ hai thành đầu hàng mới sau khi lấy phần tử đầu $\rightarrow$ tốn $O(n)$ hoặc không thể thực hiện trực tiếp.
* Duy trì đồng thời head và tail giúp **cả hai đầu thêm và lấy đều đạt $O(1)$**.

### c. Vì sao list.pop(0) không phù hợp khi hàng chờ dài?
* Trong Python, list được cài đặt dưới dạng **mảng động (dynamic array)** lưu trữ các tham chiếu trên một vùng nhớ liên tiếp.
* Khi gọi list.pop(0) để nhận cuộc gọi đầu hàng, phần tử tại chỉ số 0 bị xóa bỏ, buộc hệ thống phải **dịch chuyển toàn bộ $n - 1$ phần tử còn lại sang trái 1 vị trí** (arr[i] = arr[i+1]) để lấp khoảng trống ở đầu mảng.
* Độ phức tạp của list.pop(0) là **$O(n)$**. Vào giờ cao điểm khi tổng đài có hàng nghìn cuộc gọi chờ, mỗi lần tổng đài viên bấm nhận cuộc gọi đều phải dịch chuyển hàng nghìn phần tử, gây chậm trễ rõ rệt so với $O(1)$ của LinkedQueue.

