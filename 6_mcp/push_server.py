import os
from dotenv import load_dotenv
import requests
from pydantic import BaseModel, Field
from mcp.server.fastmcp import FastMCP

load_dotenv(override=True)

pushover_user = os.getenv("PUSHOVER_USER")
pushover_token = os.getenv("PUSHOVER_TOKEN")
pushover_url = "https://api.pushover.net/1/messages.json"


mcp = FastMCP("push_server")


class PushModelArgs(BaseModel):
    message: str = Field(description="A brief message to push")


@mcp.tool()
def push(args: PushModelArgs):
    """Send a push notification with this brief message"""
    print(f"Push: {args.message}")
    payload = {"user": pushover_user, "token": pushover_token, "message": args.message}
    requests.post(pushover_url, data=payload)
    return "Push notification sent"


if __name__ == "__main__":
    mcp.run(transport="stdio")


# Đây là file push_server.py. Ý nghĩa của file này là Lớp thông báo (Notification Layer). Nó đóng vai trò là một "người đưa tin", cho phép AI Agent gửi thông báo trực tiếp đến điện thoại của bạn thông qua dịch vụ Pushover.

# 1. Ý nghĩa tổng thể
# Trong các hệ thống Agentic AI, bạn không phải lúc nào cũng ngồi nhìn màn hình console. File này giúp Agent có khả năng "chủ động" báo cho bạn biết khi có sự kiện quan trọng (ví dụ: "Đã mua xong cổ phiếu AAPL" hoặc "Tài khoản bị thâm hụt").

# 2. Giải thích từng đoạn code
# A. Khởi tạo dịch vụ
# Python


# pushover_user = os.getenv("PUSHOVER_USER")
# pushover_token = os.getenv("PUSHOVER_TOKEN")
# pushover_url = "https://api.pushover.net/1/messages.json"
# Ý nghĩa: Thiết lập danh tính người nhận và kênh API để gửi thông báo.

# Giải thích: Pushover là một dịch vụ cung cấp API rất phổ biến để gửi thông báo từ server về điện thoại. user và token là thông tin xác thực để bảo mật thông báo.

# B. Định nghĩa Tham số thông báo (PushModelArgs)
# Python


# class PushModelArgs(BaseModel):
#     message: str = Field(description="A brief message to push")
# Ý nghĩa: Định dạng dữ liệu đầu vào theo chuẩn của Pydantic.

# Giải thích: Việc định nghĩa một BaseModel giúp AI Agent hiểu rõ nó cần cung cấp tham số gì (trong trường hợp này là message) và giúp mã nguồn của bạn kiểm tra lỗi dữ liệu đầu vào trước khi thực hiện lệnh gửi.

# C. Công cụ gửi thông báo (push)
# Python


# @mcp.tool()
# def push(args: PushModelArgs):
#     """Send a push notification with this brief message"""
#     payload = {"user": pushover_user, "token": pushover_token, "message": args.message}
#     requests.post(pushover_url, data=payload)
#     return "Push notification sent"
# Ý nghĩa: Biến khả năng gửi thông báo thành một công cụ (Tool) của MCP.

# Giải thích:

# @mcp.tool(): Đăng ký hàm này để Agent có thể nhìn thấy và sử dụng.

# requests.post(...): Gửi dữ liệu tới API của Pushover.

# return: Trả về xác nhận để Agent biết thông báo đã được gửi thành công.

# Tóm tắt luồng hoạt động
# Kích hoạt: Khi Agent thực hiện xong một nhiệm vụ (như mua cổ phiếu thành công trong accounts_server.py), nó sẽ quyết định: "Tôi cần thông báo cho chủ nhân".

# Gọi lệnh: Agent gọi công cụ push thông qua push_server với nội dung cụ thể.

# Xử lý: push_server nhận dữ liệu, đóng gói vào payload và gửi một yêu cầu POST tới máy chủ Pushover.

# Kết quả: Điện thoại của bạn nhận được thông báo ngay lập tức.