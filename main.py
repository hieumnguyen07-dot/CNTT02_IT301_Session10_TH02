"""Chương trình menu dòng lệnh hàng chờ tổng đài Mobifone. Chạy: python main.py"""
from tong_dai import make_queue, incoming, answer, waiting


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== MOBIFONE - TỔNG ĐÀI 9090 =====")
    print("1. Xem hàng chờ")
    print("2. Có cuộc gọi đến")
    print("3. Nhận cuộc gọi")
    print("4. Xem cuộc gọi tiếp theo")
    print("5. Thoát")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    call_queue = make_queue()
    while True:
        show_menu()
        menu_choice = input("Chọn chức năng (1-5): ").strip()
        if menu_choice == "1":
            waiting_calls = waiting(call_queue)
            if not waiting_calls:
                print("Không có cuộc gọi đang chờ.")
            else:
                for position, (call_code, phone_number) in enumerate(waiting_calls, start=1):
                    print(f"{position}. {call_code} | {phone_number}")
                print(f"Đang chờ: {call_queue.size()} cuộc gọi")
        elif menu_choice == "2":
            raw_phone = input("Số điện thoại: ")
            try:
                call_code, phone_number = incoming(call_queue, raw_phone)
                print(f"Đã xếp {call_code} ({phone_number}), vị trí {call_queue.size()}.")
            except ValueError as error:
                print(f"Lỗi: {error}")
        elif menu_choice == "3":
            try:
                call_code, phone_number = answer(call_queue)
                print(f"Đang nghe {call_code} ({phone_number}).")
            except ValueError as error:
                print(f"Lỗi: {error}")
        elif menu_choice == "4":
            if call_queue.is_empty():
                print("Không có cuộc gọi đang chờ.")
            else:
                call_code, phone_number = call_queue.peek()
                print(f"Tiếp theo: {call_code} ({phone_number})")
        elif menu_choice == "5":
            print("Tổng đài kết thúc ca trực. Tạm biệt!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()
