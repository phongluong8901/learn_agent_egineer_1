from mcp.server.fastmcp import FastMCP
from accounts import Account

mcp = FastMCP("accounts_server")

@mcp.tool()
async def get_balance(name: str) -> float:
    """Get the cash balance of the given account name.

    Args:
        name: The name of the account holder
    """
    return Account.get(name).balance

@mcp.tool()
async def get_holdings(name: str) -> dict[str, int]:
    """Get the holdings of the given account name.

    Args:
        name: The name of the account holder
    """
    return Account.get(name).holdings

@mcp.tool()
async def buy_shares(name: str, symbol: str, quantity: int, rationale: str) -> float:
    """Buy shares of a stock.

    Args:
        name: The name of the account holder
        symbol: The symbol of the stock
        quantity: The quantity of shares to buy
        rationale: The rationale for the purchase and fit with the account's strategy
    """
    return Account.get(name).buy_shares(symbol, quantity, rationale)


@mcp.tool()
async def sell_shares(name: str, symbol: str, quantity: int, rationale: str) -> float:
    """Sell shares of a stock.

    Args:
        name: The name of the account holder
        symbol: The symbol of the stock
        quantity: The quantity of shares to sell
        rationale: The rationale for the sale and fit with the account's strategy
    """
    return Account.get(name).sell_shares(symbol, quantity, rationale)

@mcp.tool()
async def change_strategy(name: str, strategy: str) -> str:
    """At your discretion, if you choose to, call this to change your investment strategy for the future.

    Args:
        name: The name of the account holder
        strategy: The new strategy for the account
    """
    return Account.get(name).change_strategy(strategy)

@mcp.resource("accounts://accounts_server/{name}")
async def read_account_resource(name: str) -> str:
    account = Account.get(name.lower())
    return account.report()

@mcp.resource("accounts://strategy/{name}")
async def read_strategy_resource(name: str) -> str:
    account = Account.get(name.lower())
    return account.get_strategy()

if __name__ == "__main__":
    mcp.run(transport='stdio')

# Để giúp bạn hiểu sâu hơn về kiến trúc của hệ thống MCP Server này, tôi sẽ giải thích chi tiết ý nghĩa và từng đoạn mã. Hệ thống này được xây dựng dựa trên nguyên lý "Server-Client" (Máy chủ - Khách hàng), trong đó Server phơi bày các khả năng (công cụ/tài nguyên) để AI Client có thể truy cập và điều khiển.

# 1. Ý nghĩa tổng thể
# Đoạn code này định nghĩa một MCP Server đóng vai trò là "cầu nối" dữ liệu và hành động.

# Mục tiêu: Cho phép AI (như Claude hoặc các Agent tự động) có thể "nhìn thấy" thông tin tài khoản (số dư, danh mục) và "tác động" (mua/bán cổ phiếu) một cách an toàn thông qua các hàm đã được định nghĩa sẵn.

# Cách vận hành: Nó chạy ngầm qua luồng stdio (cổng nhập xuất tiêu chuẩn), cho phép Agent kết nối trực tiếp vào môi trường máy tính mà không cần cấu hình mạng phức tạp.

# 2. Giải thích từng đoạn code
# A. Khởi tạo và kết nối
# Python


# from mcp.server.fastmcp import FastMCP
# from accounts import Account

# mcp = FastMCP("accounts_server")
# Ý nghĩa: Thiết lập danh tính cho Server.

# Giải thích: FastMCP là framework giúp việc viết Server trở nên cực nhanh. accounts_server là tên định danh giúp Client nhận diện đúng Server này khi hệ thống có nhiều kết nối cùng lúc.

# B. Định nghĩa các Công cụ (Tools - Hành động)
# Python


# @mcp.tool()
# async def buy_shares(name: str, symbol: str, quantity: int, rationale: str) -> float:
#     """..."""
#     return Account.get(name).buy_shares(symbol, quantity, rationale)
# Ý nghĩa: Biến logic Python thành "kỹ năng" của AI.

# Giải thích:

# @mcp.tool(): Đây là bộ trang trí (decorator). Nó tự động "đăng ký" hàm này vào danh sách công cụ mà Agent có thể sử dụng.

# Docstring ("""..."""): Rất quan trọng! AI đọc phần mô tả này để biết khi nào cần gọi hàm này và cần truyền tham số gì.

# Logic thực thi: Nó gọi trực tiếp vào lớp Account để xử lý nghiệp vụ tài chính thực tế.

# C. Định nghĩa các Tài nguyên (Resources - Dữ liệu)
# Python


# @mcp.resource("accounts://accounts_server/{name}")
# async def read_account_resource(name: str) -> str:
#     account = Account.get(name.lower())
#     return account.report()
# Ý nghĩa: Cung cấp dữ liệu dạng "tĩnh" theo URI.

# Giải thích:

# URI Schema (accounts://...): Giúp AI truy cập dữ liệu theo đường dẫn, giống như cách bạn mở file.

# read_account_resource: Hàm này trả về một báo cáo dạng văn bản (report). Đây là cách AI "xem" tình trạng tài khoản mà không cần gọi từng hàm lấy số dư hay danh mục riêng lẻ.

# D. Khởi chạy Server
# Python


# if __name__ == "__main__":
#     mcp.run(transport='stdio')
# Ý nghĩa: Bắt đầu vòng lặp lắng nghe lệnh từ Agent.

# Giải thích: transport='stdio' chỉ định rằng Server sẽ giao tiếp thông qua "băng chuyền" dữ liệu (stdin/stdout) của máy tính. Khi Agent gửi lệnh, Server sẽ nhận qua luồng này, thực thi, và gửi kết quả ngược lại cùng trên luồng đó.

# Tóm tắt luồng logic
# Khám phá: Agent kết nối tới Server, Server tự động gửi danh sách các hàm có @mcp.tool() và @mcp.resource() cho Agent biết.

# Quyết định: Agent dựa vào mô tả trong docstring để tự quyết định gọi hàm nào.

# Thực thi: Server chạy code Python tương ứng (ví dụ: mua cổ phiếu) và trả về kết quả (ví dụ: số dư mới).