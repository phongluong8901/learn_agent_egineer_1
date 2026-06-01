import mcp
from mcp.client.stdio import stdio_client
from mcp import StdioServerParameters
from agents import FunctionTool
import json

params = StdioServerParameters(command="uv", args=["run", "accounts_server.py"], env=None)


async def list_accounts_tools():
    async with stdio_client(params) as streams:
        async with mcp.ClientSession(*streams) as session:
            await session.initialize()
            tools_result = await session.list_tools()
            return tools_result.tools
        
async def call_accounts_tool(tool_name, tool_args):
    async with stdio_client(params) as streams:
        async with mcp.ClientSession(*streams) as session:
            await session.initialize()
            result = await session.call_tool(tool_name, tool_args)
            return result
            
async def read_accounts_resource(name):
    async with stdio_client(params) as streams:
        async with mcp.ClientSession(*streams) as session:
            await session.initialize()
            result = await session.read_resource(f"accounts://accounts_server/{name}")
            return result.contents[0].text
        
async def read_strategy_resource(name):
    async with stdio_client(params) as streams:
        async with mcp.ClientSession(*streams) as session:
            await session.initialize()
            result = await session.read_resource(f"accounts://strategy/{name}")
            return result.contents[0].text

async def get_accounts_tools_openai():
    openai_tools = []
    for tool in await list_accounts_tools():
        schema = {**tool.inputSchema, "additionalProperties": False}
        openai_tool = FunctionTool(
            name=tool.name,
            description=tool.description,
            params_json_schema=schema,
            on_invoke_tool=lambda ctx, args, toolname=tool.name: call_accounts_tool(toolname, json.loads(args))
                
        )
        openai_tools.append(openai_tool)
    return openai_tools

# Đoạn code bạn gửi là một ví dụ điển hình về việc "bắc cầu" (bridging): nó lấy các tính năng từ một hệ thống bên ngoài (MCP Server) và biến chúng thành các hàm mà mô hình ngôn ngữ (như OpenAI) có thể sử dụng.

# Dưới đây là giải thích chi tiết ý nghĩa tổng thể và từng đoạn code.

# 1. Ý nghĩa tổng thể
# Trong lập trình AI Agents, thường có sự tách biệt: Agent (bộ não xử lý) và Tools/Resources (thông tin hoặc hành động bên ngoài).

# Ý nghĩa: Code này đóng vai trò là một "người phiên dịch". Nó sử dụng giao thức MCP (Model Context Protocol) để kết nối ứng dụng AI của bạn với accounts_server.py. Nhờ đó, AI có thể đọc dữ liệu tài khoản hoặc thực hiện các thao tác tài chính mà không cần phải viết code xử lý trực tiếp bên trong Agent.

# 2. Giải thích từng đoạn code
# A. Thiết lập kênh giao tiếp
# Python


# params = StdioServerParameters(command="uv", args=["run", "accounts_server.py"], env=None)
# Ý nghĩa: Đây là cấu hình "khởi động".

# Giải thích: Nó ra lệnh cho hệ thống chạy file accounts_server.py. Thay vì giao tiếp qua internet, nó dùng stdio (cổng nhập xuất tiêu chuẩn của hệ điều hành) để gửi và nhận lệnh giữa Client và Server.

# B. Các hàm đọc dữ liệu (Resources)
# Python


# async def read_accounts_resource(name):
#     # ... kết nối tới server ...
#     result = await session.read_resource(f"accounts://accounts_server/{name}")
#     return result.contents[0].text
# Ý nghĩa: Cho phép AI "đọc" dữ liệu từ Server.

# Giải thích: Các hàm này giống như một trình duyệt web đi vào một đường dẫn (URI). Ví dụ: accounts://... là địa chỉ để lấy dữ liệu tài khoản. Nó trả về nội dung dưới dạng văn bản để AI có thể phân tích.

# C. Các hàm điều khiển công cụ (Tools)
# Python


# async def list_accounts_tools():
#     # ...
#     return tools_result.tools

# async def call_accounts_tool(tool_name, tool_args):
#     # ...
#     return result
# Ý nghĩa: Cho phép AI "thực hiện hành động" trên Server.

# Giải thích: * list_accounts_tools: AI hỏi Server: "Bạn có thể làm được gì?". Server trả về danh sách các khả năng.

# call_accounts_tool: Khi AI chọn một công cụ, nó sẽ gửi tên công cụ và tham số cần thiết qua hàm này để Server thực thi.

# D. Đoạn mã "Bắc cầu" sang OpenAI (Quan trọng nhất)
# Python


# def get_accounts_tools_openai():
#     # ...
#     openai_tool = FunctionTool(
#         name=tool.name,
#         description=tool.description,
#         params_json_schema=schema,
#         on_invoke_tool=lambda ctx, args, toolname=tool.name: call_accounts_tool(toolname, json.loads(args))
#     )
# Ý nghĩa: Chuyển đổi định dạng công cụ của MCP sang định dạng mà OpenAI yêu cầu.

# Giải thích:

# OpenAI cần một định dạng gọi là Function Calling.

# Đoạn code này duyệt qua danh sách công cụ lấy từ MCP, sau đó "gói" chúng vào đối tượng FunctionTool.

# Tham số on_invoke_tool là một "hành động tự động": Nếu OpenAI quyết định dùng tool, nó sẽ tự động kích hoạt call_accounts_tool để gửi lệnh tới Server.

# Tóm tắt luồng hoạt động
# Kết nối: Mở đường ống giao tiếp với accounts_server.py.

# Học hỏi: Client hỏi Server xem có công cụ/tài nguyên nào.

# Phiên dịch: Biến các công cụ đó thành ngôn ngữ mà OpenAI hiểu (JSON Schema).

# Thực thi: Khi OpenAI nói "Tôi muốn gọi tool X", code sẽ đóng gói yêu cầu đó và đẩy qua đường ống stdio để Server thực hiện.