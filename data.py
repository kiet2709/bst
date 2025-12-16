# data.py
from bst import CustomerBST, SERIAL_COUNTERS

bst = CustomerBST()

def init_sample_data():
    global SERIAL_COUNTERS
    SERIAL_COUNTERS = {k: 1 for k in SERIAL_COUNTERS}
    samples = [
        ("CRM", "Nguyen Van An", "0901234561"),
        ("HRM", "Tran Thi Be", "0912345678"),
        ("DEV", "Le Van Cuong", "0923456789"),
        ("ACC", "Pham Thi Dung", "0934567890"),
        ("MKT", "Hoang Van Em", "0945678901"),
        ("BOD", "Nguyen Sep", "0999999999"),
        ("CRM", "Khach Hang 2", "0988888888"),
    ]
    for prefix, ten, sdt in samples:
        ma = bst._generate_new_ma(prefix)
        bst.insert(ma, ten, sdt)

# Gọi khi khởi động
init_sample_data()