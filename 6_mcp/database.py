import sqlite3
import json
from datetime import datetime
from dotenv import load_dotenv

load_dotenv(override=True)

DB = "accounts.db"


with sqlite3.connect(DB) as conn:
    cursor = conn.cursor()
    cursor.execute('CREATE TABLE IF NOT EXISTS accounts (name TEXT PRIMARY KEY, account TEXT)')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            datetime DATETIME,
            type TEXT,
            message TEXT
        )
    ''')
    cursor.execute('CREATE TABLE IF NOT EXISTS market (date TEXT PRIMARY KEY, data TEXT)')
    conn.commit()

def write_account(name, account_dict):
    json_data = json.dumps(account_dict)
    with sqlite3.connect(DB) as conn:
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO accounts (name, account)
            VALUES (?, ?)
            ON CONFLICT(name) DO UPDATE SET account=excluded.account
        ''', (name.lower(), json_data))
        conn.commit()

def read_account(name):
    with sqlite3.connect(DB) as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT account FROM accounts WHERE name = ?', (name.lower(),))
        row = cursor.fetchone()
        return json.loads(row[0]) if row else None
    
def write_log(name: str, type: str, message: str):
    """
    Write a log entry to the logs table.
    
    Args:
        name (str): The name associated with the log
        type (str): The type of log entry
        message (str): The log message
    """
    now = datetime.now().isoformat()
    
    with sqlite3.connect(DB) as conn:
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO logs (name, datetime, type, message)
            VALUES (?, datetime('now'), ?, ?)
        ''', (name.lower(), type, message))
        conn.commit()

def read_log(name: str, last_n=10):
    """
    Read the most recent log entries for a given name.
    
    Args:
        name (str): The name to retrieve logs for
        last_n (int): Number of most recent entries to retrieve
        
    Returns:
        list: A list of tuples containing (datetime, type, message)
    """
    with sqlite3.connect(DB) as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT datetime, type, message FROM logs 
            WHERE name = ? 
            ORDER BY datetime DESC
            LIMIT ?
        ''', (name.lower(), last_n))
        
        return reversed(cursor.fetchall())

def write_market(date: str, data: dict) -> None:
    data_json = json.dumps(data)
    with sqlite3.connect(DB) as conn:
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO market (date, data)
            VALUES (?, ?)
            ON CONFLICT(date) DO UPDATE SET data=excluded.data
        ''', (date, data_json))
        conn.commit()

def read_market(date: str) -> dict | None:
    with sqlite3.connect(DB) as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT data FROM market WHERE date = ?', (date,))
        row = cursor.fetchone()
        return json.loads(row[0]) if row else None
    
# Đây là file database.py. Ý nghĩa của file này là đóng vai trò là lớp lưu trữ bền vững (Persistence Layer). Trong các ứng dụng Agentic AI, dữ liệu không nên chỉ nằm trong bộ nhớ RAM (vì sẽ mất khi tắt chương trình), do đó ta cần một cơ sở dữ liệu để ghi lại trạng thái tài khoản, nhật ký hoạt động và dữ liệu thị trường.

# 1. Ý nghĩa tổng thể
# Đoạn code này sử dụng SQLite — một cơ sở dữ liệu dạng file đơn giản, gọn nhẹ — để lưu trữ thông tin. Thay vì xử lý các tệp tin phức tạp, nó cung cấp các hàm tiện ích để:

# Lưu trạng thái (write_account): Chuyển đổi đối tượng Python (Dictionary) thành chuỗi JSON và lưu vào DB.

# Ghi nhật ký (write_log): Lưu lại mọi hoạt động của Agent để phục vụ việc kiểm tra (audit) hoặc gỡ lỗi (debug).

# Lưu thị trường (write_market): Lưu trữ giá cả chứng khoán theo ngày.

# 2. Giải thích từng đoạn code
# A. Thiết lập cơ sở dữ liệu
# Python


# with sqlite3.connect(DB) as conn:
#     cursor = conn.cursor()
#     cursor.execute('CREATE TABLE IF NOT EXISTS accounts (...)')
#     cursor.execute('CREATE TABLE IF NOT EXISTS logs (...)')
#     cursor.execute('CREATE TABLE IF NOT EXISTS market (...)')
# Ý nghĩa: Khởi tạo cấu trúc bảng ngay khi chạy chương trình.

# Giải thích: Nó tạo 3 bảng chính:

# accounts: Lưu thông tin tài khoản (Key-Value: name -> data).

# logs: Lưu lịch sử hành động (ID tự động, tên, thời gian, loại log, nội dung).

# market: Lưu dữ liệu chứng khoán theo ngày (Date -> data).

# B. Xử lý Tài khoản (write_account & read_account)
# Python


# cursor.execute('''
#     INSERT INTO accounts (name, account) VALUES (?, ?)
#     ON CONFLICT(name) DO UPDATE SET account=excluded.account
# ''', (name.lower(), json_data))
# Ý nghĩa: Lưu trữ và cập nhật trạng thái tài khoản.

# Giải thích: Sử dụng ON CONFLICT rất quan trọng. Nếu tài khoản đã tồn tại (trùng tên), nó sẽ cập nhật dữ liệu cũ bằng dữ liệu mới thay vì báo lỗi. json.dumps và json.loads được dùng để "đóng gói" object Python phức tạp thành văn bản để lưu vào cột TEXT trong SQL.

# C. Xử lý Nhật ký (write_log & read_log)
# write_log: Tự động lấy thời gian hiện tại (datetime('now')) và lưu lại mọi hành động. Đây là "hộp đen" của hệ thống, giúp bạn biết Agent đã làm gì, lúc nào.

# read_log: Truy vấn danh sách các hành động gần nhất của một người dùng cụ thể. Nó dùng ORDER BY datetime DESC để đảm bảo lấy ra những hành động mới nhất trước.

# D. Xử lý Dữ liệu Thị trường (write_market & read_market)
# Ý nghĩa: Lưu trữ dữ liệu chứng khoán theo ngày để AI có thể tra cứu nhanh mà không cần gọi API thực tế mỗi lần (tiết kiệm thời gian và chi phí).

# Giải thích: Giống như accounts, nó sử dụng cơ chế ON CONFLICT để đảm bảo mỗi ngày chỉ có một bản ghi dữ liệu thị trường duy nhất, tránh trùng lặp.

# Tóm tắt luồng hoạt động của DB:
# Dữ liệu Python: Các class (Account, Transaction) muốn lưu dữ liệu -> Gọi các hàm trong database.py.

# Đóng gói: Các hàm này chuyển đổi dữ liệu Python thành JSON.

# Lưu trữ: Gửi vào sqlite3 để lưu vào tệp accounts.db.

# Truy vấn: Khi cần, Agent yêu cầu read_... -> Dữ liệu từ file .db được load lại, giải mã (decode) từ JSON về Python object để Agent tiếp tục xử lý.