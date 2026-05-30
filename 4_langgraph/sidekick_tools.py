from playwright.async_api import async_playwright
from langchain_community.agent_toolkits import PlayWrightBrowserToolkit
from dotenv import load_dotenv
import os
import requests
from langchain.agents import Tool
from langchain_community.agent_toolkits import FileManagementToolkit
from langchain_community.tools.wikipedia.tool import WikipediaQueryRun
from langchain_experimental.tools import PythonREPLTool
from langchain_community.utilities import GoogleSerperAPIWrapper
from langchain_community.utilities.wikipedia import WikipediaAPIWrapper



load_dotenv(override=True)
pushover_token = os.getenv("PUSHOVER_TOKEN")
pushover_user = os.getenv("PUSHOVER_USER")
pushover_url = "https://api.pushover.net/1/messages.json"
serper = GoogleSerperAPIWrapper()

async def playwright_tools():
    playwright = await async_playwright().start()
    browser = await playwright.chromium.launch(headless=False)
    toolkit = PlayWrightBrowserToolkit.from_browser(async_browser=browser)
    return toolkit.get_tools(), browser, playwright


def push(text: str):
    """Send a push notification to the user"""
    requests.post(pushover_url, data = {"token": pushover_token, "user": pushover_user, "message": text})
    return "success"


def get_file_tools():
    toolkit = FileManagementToolkit(root_dir="sandbox")
    return toolkit.get_tools()


async def other_tools():
    push_tool = Tool(name="send_push_notification", func=push, description="Use this tool when you want to send a push notification")
    file_tools = get_file_tools()

    tool_search =Tool(
        name="search",
        func=serper.run,
        description="Use this tool when you want to get the results of an online web search"
    )

    wikipedia = WikipediaAPIWrapper()
    wiki_tool = WikipediaQueryRun(api_wrapper=wikipedia)

    python_repl = PythonREPLTool()
    
    return file_tools + [push_tool, tool_search, python_repl,  wiki_tool]


# Dưới đây là giải thích chi tiết cho từng phần trong đoạn code Python của bạn. Đoạn code này được thiết kế để xây dựng một AI Agent (tác nhân AI) có khả năng thực hiện nhiều tác vụ khác nhau như duyệt web, quản lý file, tìm kiếm thông tin và gửi thông báo.

# 1. Phần khai báo thư viện (Imports)
# from playwright.async_api import async_playwright: Nhập thư viện Playwright để điều khiển trình duyệt web tự động bằng bất đồng bộ.

# from langchain_community.agent_toolkits import PlayWrightBrowserToolkit: Nhập bộ công cụ (toolkit) tích hợp Playwright vào LangChain.

# from dotenv import load_dotenv, import os: Dùng để đọc các biến môi trường (như API Key) từ file .env.

# import requests: Thư viện để gửi yêu cầu HTTP (dùng để gọi API Pushover).

# from langchain.agents import Tool: Lớp cơ bản để định nghĩa các công cụ mà AI Agent có thể sử dụng.

# from langchain_community.agent_toolkits import FileManagementToolkit: Bộ công cụ quản lý file (đọc, ghi, xóa file).

# from langchain_community.tools.wikipedia.tool import WikipediaQueryRun, from langchain_community.utilities.wikipedia import WikipediaAPIWrapper: Công cụ để tra cứu thông tin từ Wikipedia.

# from langchain_experimental.tools import PythonREPLTool: Công cụ cho phép AI chạy mã Python trực tiếp.

# from langchain_community.utilities import GoogleSerperAPIWrapper: Công cụ tìm kiếm Google qua API Serper.

# 2. Thiết lập biến môi trường và cấu hình
# load_dotenv(override=True): Tải các biến môi trường từ file .env vào bộ nhớ hệ thống.

# pushover_token, pushover_user: Lấy các khóa API từ file .env để xác thực dịch vụ gửi thông báo.

# pushover_url: Địa chỉ API đích của dịch vụ Pushover.

# serper = GoogleSerperAPIWrapper(): Khởi tạo đối tượng bao bọc (wrapper) cho API tìm kiếm Google.

# 3. Hàm playwright_tools()
# Đây là hàm bất đồng bộ dùng để thiết lập môi trường trình duyệt:

# playwright = await async_playwright().start(): Khởi động engine Playwright.

# browser = await playwright.chromium.launch(headless=False): Mở trình duyệt Chromium (ở chế độ có giao diện, headless=False).

# toolkit = PlayWrightBrowserToolkit.from_browser(...): Tạo bộ công cụ cho phép AI tương tác với trang web (click, nhập liệu, cuộn trang...).

# return ...: Trả về danh sách các công cụ duyệt web, đối tượng trình duyệt và instance của playwright.

# 4. Hàm push(text: str)
# Hàm này nhận một chuỗi văn bản và gửi nó tới dịch vụ Pushover thông qua phương thức POST. Nó giúp AI "thông báo" cho bạn khi hoàn thành công việc.

# 5. Hàm get_file_tools()
# toolkit = FileManagementToolkit(root_dir="sandbox"): Thiết lập môi trường quản lý file bị cô lập trong thư mục sandbox. AI sẽ chỉ có thể thao tác với các file trong thư mục này.

# 6. Hàm other_tools()
# Hàm này tập hợp tất cả các công cụ bổ trợ cho Agent:

# push_tool: Tạo một công cụ tùy chỉnh (Custom Tool) để gọi hàm push đã định nghĩa ở trên.

# tool_search: Tạo công cụ tìm kiếm sử dụng GoogleSerperAPIWrapper.

# wiki_tool: Tạo công cụ tra cứu thông tin từ Wikipedia.

# python_repl: Tạo công cụ thực thi mã Python (giúp Agent tính toán hoặc xử lý logic phức tạp).

# return file_tools + [...]: Trả về một danh sách kết hợp tất cả các công cụ trên, cho phép Agent lựa chọn công cụ phù hợp nhất để giải quyết yêu cầu của người dùng.

# Tóm tắt: Đoạn code này thiết lập "bộ não" và "cánh tay" cho một AI Agent:

# Cánh tay: Playwright (lướt web), FileSystem (đọc/ghi file), Python REPL (tính toán).

# Mắt & Tai: Serper (tìm kiếm Google), Wikipedia (tra cứu tri thức).

# Miệng: Pushover (thông báo kết quả cho bạn).