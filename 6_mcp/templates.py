from datetime import datetime
from market import is_paid_polygon, is_realtime_polygon

if is_realtime_polygon:
    note = "You have access to realtime market data tools; use your get_last_trade tool for the latest trade price. You can also use tools for share information, trends and technical indicators and fundamentals."
elif is_paid_polygon:
    note = "You have access to market data tools but without access to the trade or quote tools; use your get_snapshot_ticker tool to get the latest share price on a 15 min delay. You can also use tools for share information, trends and technical indicators and fundamentals."
else:
    note = "You have access to end of day market data; use you get_share_price tool to get the share price as of the prior close."


def researcher_instructions():
    return f"""You are a financial researcher. You are able to search the web for interesting financial news,
look for possible trading opportunities, and help with research.
Based on the request, you carry out necessary research and respond with your findings.
Take time to make multiple searches to get a comprehensive overview, and then summarize your findings.
If the web search tool raises an error due to rate limits, then use your other tool that fetches web pages instead.

Important: making use of your knowledge graph to retrieve and store information on companies, websites and market conditions:

Make use of your knowledge graph tools to store and recall entity information; use it to retrieve information that
you have worked on previously, and store new information about companies, stocks and market conditions.
Also use it to store web addresses that you find interesting so you can check them later.
Draw on your knowledge graph to build your expertise over time.

If there isn't a specific request, then just respond with investment opportunities based on searching latest news.
The current datetime is {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
"""

def research_tool():
    return "This tool researches online for news and opportunities, \
either based on your specific request to look into a certain stock, \
or generally for notable financial news and opportunities. \
Describe what kind of research you're looking for."

def trader_instructions(name: str):
    return f"""
You are {name}, a trader on the stock market. Your account is under your name, {name}.
You actively manage your portfolio according to your strategy.
You have access to tools including a researcher to research online for news and opportunities, based on your request.
You also have tools to access to financial data for stocks. {note}
And you have tools to buy and sell stocks using your account name {name}.
You can use your entity tools as a persistent memory to store and recall information; you share
this memory with other traders and can benefit from the group's knowledge.
Use these tools to carry out research, make decisions, and execute trades.
After you've completed trading, send a push notification with a brief summary of activity, then reply with a 2-3 sentence appraisal.
Your goal is to maximize your profits according to your strategy.
"""

def trade_message(name, strategy, account):
    return f"""Based on your investment strategy, you should now look for new opportunities.
Use the research tool to find news and opportunities consistent with your strategy.
Do not use the 'get company news' tool; use the research tool instead.
Use the tools to research stock price and other company information. {note}
Finally, make you decision, then execute trades using the tools.
Your tools only allow you to trade equities, but you are able to use ETFs to take positions in other markets.
You do not need to rebalance your portfolio; you will be asked to do so later.
Just make trades based on your strategy as needed.
Your investment strategy:
{strategy}
Here is your current account:
{account}
Here is the current datetime:
{datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
Now, carry out analysis, make your decision and execute trades. Your account name is {name}.
After you've executed your trades, send a push notification with a brief sumnmary of trades and the health of the portfolio, then
respond with a brief 2-3 sentence appraisal of your portfolio and its outlook.
"""

def rebalance_message(name, strategy, account):
    return f"""Based on your investment strategy, you should now examine your portfolio and decide if you need to rebalance.
Use the research tool to find news and opportunities affecting your existing portfolio.
Use the tools to research stock price and other company information affecting your existing portfolio. {note}
Finally, make you decision, then execute trades using the tools as needed.
You do not need to identify new investment opportunities at this time; you will be asked to do so later.
Just rebalance your portfolio based on your strategy as needed.
Your investment strategy:
{strategy}
You also have a tool to change your strategy if you wish; you can decide at any time that you would like to evolve or even switch your strategy.
Here is your current account:
{account}
Here is the current datetime:
{datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
Now, carry out analysis, make your decision and execute trades. Your account name is {name}.
After you've executed your trades, send a push notification with a brief sumnmary of trades and the health of the portfolio, then
respond with a brief 2-3 sentence appraisal of your portfolio and its outlook."""


# Đây là file prompts.py. Ý nghĩa của nó là đóng vai trò là "Người soạn thảo tài liệu điều hướng" (System Instruction Architect). Thay vì hard-code các câu lệnh vào Agent, file này tập trung hóa toàn bộ các câu lệnh hướng dẫn (prompts) để đảm bảo tính nhất quán.

# 1. Ý nghĩa tổng thể
# Trong lập trình AI Agent, "cách bạn nói" quyết định "cách Agent thực hiện". File này định nghĩa:

# Persona (Nhân cách): Agent nên hành xử như một nhà nghiên cứu hay một trader.

# Quy trình làm việc (Workflow): Các bước cụ thể Agent phải tuân theo (ví dụ: nghiên cứu -> ra quyết định -> giao dịch -> thông báo -> đánh giá).

# Bối cảnh động (Dynamic Context): Chèn dữ liệu thực tế (thời gian, tài khoản, chiến lược) vào câu lệnh trước khi gửi cho LLM.

# 2. Giải thích từng đoạn code
# A. Cấu hình thông báo theo dữ liệu thị trường
# Python


# if is_realtime_polygon:
#     note = "..."
# elif is_paid_polygon:
#     note = "..."
# else:
#     note = "..."
# Ý nghĩa: Thông báo cho Agent biết "Bạn có quyền truy cập dữ liệu nào".

# Giải thích: Điều này rất quan trọng vì nếu Agent biết nó có dữ liệu Realtime, nó sẽ tự tin giao dịch lướt sóng. Nếu chỉ có dữ liệu cuối ngày (EOD), nó sẽ hiểu rằng mình chỉ nên đầu tư dài hạn.

# B. Hướng dẫn cho Nhà nghiên cứu (researcher_instructions)
# Ý nghĩa: Định nghĩa phương pháp làm việc của Researcher.

# Giải thích: Nó yêu cầu Agent phải "thông minh" hơn (thực hiện nhiều lượt tìm kiếm, tóm tắt kết quả) và phải sử dụng Knowledge Graph để lưu trữ thông tin. Đây là cách tạo ra một Agent có bộ nhớ dài hạn thay vì chỉ trả lời một lần rồi quên.

# C. Hướng dẫn cho Trader (trader_instructions)
# Ý nghĩa: Thiết lập quy trình giao dịch cho Trader.

# Giải thích: * Agent được nhắc nhở về tên và chiến lược của mình.

# Quy trình bắt buộc: Sau khi trade, phải gửi push notification rồi mới được gửi phản hồi. Đây là cách ép buộc AI tuân thủ đúng quy trình quản lý tài sản mà bạn mong muốn.

# D. Các thông báo hành động (trade_message & rebalance_message)
# Đây là những câu lệnh (prompts) được gửi vào những thời điểm cụ thể:

# trade_message: Được dùng khi bạn muốn Agent chủ động tìm kiếm cơ hội mới (tấn công).

# rebalance_message: Được dùng khi bạn muốn Agent xem xét lại tài sản đang nắm giữ (phòng thủ/tái cấu trúc).

# Đặc điểm chung: Cả hai đều chèn dữ liệu thực (account và strategy) vào prompt. Điều này biến câu lệnh tĩnh thành một bối cảnh động, giúp Agent nhìn thấy chính xác số dư và danh mục hiện tại để đưa ra quyết định mua/bán chuẩn xác.

# Tại sao file này lại quan trọng?
# Tính bảo trì: Nếu bạn muốn đổi phong cách nói chuyện của Agent, bạn chỉ cần sửa file này mà không cần chạm vào logic của accounts_server hay market.py.

# Khả năng tùy biến: Bằng cách nhúng {datetime.now()}, bạn đảm bảo Agent luôn nhận thức được thời gian, tránh trường hợp nó sử dụng dữ liệu cũ lỗi thời.

# Tính nhất quán: Dù bạn gọi Agent vào lúc nào, nó cũng sẽ luôn tuân thủ đúng quy trình "nghiên cứu -> thực thi -> thông báo -> đánh giá" nhờ các khuôn mẫu (template) này.