from mcp.server.fastmcp import FastMCP
from market import get_share_price

mcp = FastMCP("market_server")

@mcp.tool()
async def lookup_share_price(symbol: str) -> float:
    """This tool provides the current price of the given stock symbol.

    Args:
        symbol: the symbol of the stock
    """
    return get_share_price(symbol)

if __name__ == "__main__":
    mcp.run(transport='stdio')

# Đoạn code này là một MCP Server khác, chuyên biệt để cung cấp dữ liệu thị trường. Nếu accounts_server quản lý tiền bạc, thì market_server này giống như một "trạm cung cấp thông tin thời gian thực".

# 1. Ý nghĩa tổng thể
# Đây là một dịch vụ nhỏ, tách biệt để Agent có thể tra cứu giá cổ phiếu. Việc tách biệt này tuân thủ nguyên tắc Microservices (chia nhỏ hệ thống):

# Nếu bạn muốn thay đổi nguồn lấy giá cổ phiếu (ví dụ: chuyển từ Yahoo Finance sang Bloomberg), bạn chỉ cần sửa file market.py, không cần đụng chạm đến server quản lý tài khoản.

# Agent có thể kết nối với nhiều Server MCP cùng một lúc để kết hợp dữ liệu từ nhiều nguồn khác nhau.

# 2. Giải thích từng đoạn code
# A. Khởi tạo
# Python


# mcp = FastMCP("market_server")
# Ý nghĩa: Định danh Server này là market_server. Khi Agent kết nối, nó sẽ thấy danh sách các công cụ thuộc server này dưới cái tên này.

# B. Định nghĩa Công cụ tra cứu
# Python


# @mcp.tool()
# async def lookup_share_price(symbol: str) -> float:
#     """This tool provides the current price of the given stock symbol.

#     Args:
#         symbol: the symbol of the stock
#     """
#     return get_share_price(symbol)
# Ý nghĩa: Đây là "kỹ năng" duy nhất của server này: Tra cứu giá.

# Giải thích: * @mcp.tool(): Biến hàm thành một công cụ mà AI có thể hiểu và gọi.

# Docstring: AI sẽ đọc mô tả này để biết: "À, nếu mình muốn biết giá cổ phiếu AAPL, mình phải gửi mã symbol là 'AAPL' vào hàm này".

# get_share_price(symbol): Hàm này được import từ file market.py. Nó thực hiện công việc thực tế là đi lấy dữ liệu từ một API hoặc Database.

# C. Khởi chạy
# Python


# if __name__ == "__main__":
#     mcp.run(transport='stdio')
# Ý nghĩa: Kích hoạt Server.

# Giải thích: Sử dụng stdio làm "đường ống" giao tiếp. Khi Agent (Client) chạy mcp.call_tool("lookup_share_price", {"symbol": "TSLA"}), Server sẽ nhận được qua luồng này, thực thi và trả kết quả float (ví dụ: 250.50) về lại cho Agent.

# Tóm tắt luồng logic của Server này
# Agent gửi yêu cầu: "Giá hiện tại của cổ phiếu Apple là bao nhiêu?"

# Client (thay mặt Agent): Gửi yêu cầu qua stdio tới market_server.

# Market Server: * Nhận yêu cầu.

# Kích hoạt hàm lookup_share_price.

# Gọi get_share_price("AAPL").

# Trả kết quả (ví dụ: 150.0) về cho Agent.