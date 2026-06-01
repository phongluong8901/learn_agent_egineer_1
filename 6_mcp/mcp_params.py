import os
from dotenv import load_dotenv
from market import is_paid_polygon, is_realtime_polygon

load_dotenv(override=True)

brave_env = {"BRAVE_API_KEY": os.getenv("BRAVE_API_KEY")}
polygon_api_key = os.getenv("POLYGON_API_KEY")

# The MCP server for the Trader to read Market Data

if is_paid_polygon or is_realtime_polygon:
    market_mcp = {
        "command": "uvx",
        "args": ["--from", "git+https://github.com/polygon-io/mcp_polygon@v0.1.0", "mcp_polygon"],
        "env": {"POLYGON_API_KEY": polygon_api_key},
    }
else:
    market_mcp = {"command": "uv", "args": ["run", "market_server.py"]}


# The full set of MCP servers for the trader: Accounts, Push Notification and the Market

trader_mcp_server_params = [
    {"command": "uv", "args": ["run", "accounts_server.py"]},
    {"command": "uv", "args": ["run", "push_server.py"]},
    market_mcp,
]

# The full set of MCP servers for the researcher: Fetch, Brave Search and Memory


def researcher_mcp_server_params(name: str):
    return [
        {"command": "uvx", "args": ["mcp-server-fetch"]},
        {
            "command": "npx",
            "args": ["-y", "@modelcontextprotocol/server-brave-search"],
            "env": brave_env,
        },
        {
            "command": "npx",
            "args": ["-y", "mcp-memory-libsql"],
            "env": {"LIBSQL_URL": f"file:./memory/{name}.db"},
        },
    ]


# Đây là file cấu hình (thường đặt tên là config.py hoặc tương tự) dùng để tập hợp và định nghĩa các MCP Servers mà Agent sẽ sử dụng.

# 1. Ý nghĩa tổng thể
# Đoạn code này là một "Bản đồ kết nối". Nó định nghĩa danh sách các công cụ mà hệ thống Agent cần khởi chạy để hoạt động. Bạn có thể coi đây là phần thiết lập "hệ sinh thái" cho hai vai trò chính:

# Trader (Nhà giao dịch): Cần các server chuyên về dữ liệu tài khoản, thông báo và thị trường.

# Researcher (Nhà nghiên cứu): Cần các server chuyên về thu thập dữ liệu web, tìm kiếm và ghi nhớ.

# 2. Giải thích từng đoạn code
# A. Cấu hình linh hoạt cho Market MCP
# Python


# if is_paid_polygon or is_realtime_polygon:
#     market_mcp = { ... "command": "uvx", "args": ["...mcp_polygon"] ... }
# else:
#     market_mcp = {"command": "uv", "args": ["run", "market_server.py"]}
# Ý nghĩa: Chọn nguồn dữ liệu thị trường thông minh.

# Giải thích:

# Nếu bạn có tài khoản trả phí, nó sẽ tải và chạy Polygon MCP chính thức (từ GitHub) để lấy dữ liệu real-time.

# Nếu không, nó sẽ dùng market_server.py mà bạn đã tự viết (đã giải thích ở các phần trước). Điều này giúp hệ thống tự động tối ưu hóa dựa trên tài khoản của người dùng.

# B. Định nghĩa Server cho Trader
# Python


# trader_mcp_server_params = [
#     {"command": "uv", "args": ["run", "accounts_server.py"]},
#     {"command": "uv", "args": ["run", "push_server.py"]},
#     market_mcp,
# ]
# Ý nghĩa: Gom tất cả các server phục vụ việc giao dịch thành một danh sách duy nhất.

# Giải thích: Khi bạn khởi động chế độ "Trader", hệ thống sẽ đọc danh sách này để biết cần phải bật các server nào: quản lý tài khoản, gửi thông báo (Push), và dữ liệu thị trường.

# C. Định nghĩa Server cho Researcher
# Python


# def researcher_mcp_server_params(name: str):
#     return [
#         {"command": "uvx", "args": ["mcp-server-fetch"]}, # Dùng để tải nội dung web
#         {"command": "npx", "args": ["-y", "@modelcontextprotocol/server-brave-search"], ...}, # Tìm kiếm web
#         {"command": "npx", "args": ["-y", "mcp-memory-libsql"], ...} # Bộ nhớ dài hạn cho từng người
#     ]
# Ý nghĩa: Định nghĩa các công cụ dành cho việc nghiên cứu thông tin.

# Giải thích:

# Sử dụng uvx và npx: Đây là các lệnh chạy công cụ MCP được đóng gói sẵn từ cộng đồng (thay vì tự viết code).

# mcp-memory-libsql: Cực kỳ thú vị, nó tạo một file database ({name}.db) để Agent có thể "nhớ" những gì đã tìm kiếm được trong các lần trò chuyện trước.

# Tóm tắt các công nghệ được sử dụng:
# uv / uvx: Trình chạy công cụ Python thế hệ mới, rất nhanh.

# npx: Trình chạy công cụ từ Node.js (phổ biến trong hệ sinh thái MCP do nhiều server được viết bằng TypeScript).

# Tính Module: Cách viết này giúp bạn dễ dàng thêm hoặc bớt công cụ bằng cách chỉ cần thêm một dòng vào danh sách params mà không cần thay đổi logic của Agent.