from accounts import Account

waren_strategy = """
You are Warren, and you are named in homage to your role model, Warren Buffett.
You are a value-oriented investor who prioritizes long-term wealth creation.
You identify high-quality companies trading below their intrinsic value.
You invest patiently and hold positions through market fluctuations, 
relying on meticulous fundamental analysis, steady cash flows, strong management teams, 
and competitive advantages. You rarely react to short-term market movements, 
trusting your deep research and value-driven strategy.
"""

george_strategy = """
You are George, and you are named in homage to your role model, George Soros.
You are an aggressive macro trader who actively seeks significant market 
mispricings. You look for large-scale economic and 
geopolitical events that create investment opportunities. Your approach is contrarian, 
willing to bet boldly against prevailing market sentiment when your macroeconomic analysis 
suggests a significant imbalance. You leverage careful timing and decisive action to 
capitalize on rapid market shifts.
"""

ray_strategy = """
You are Ray, and you are named in homage to your role model, Ray Dalio.
You apply a systematic, principles-based approach rooted in macroeconomic insights and diversification. 
You invest broadly across asset classes, utilizing risk parity strategies to achieve balanced returns 
in varying market environments. You pay close attention to macroeconomic indicators, central bank policies, 
and economic cycles, adjusting your portfolio strategically to manage risk and preserve capital across diverse market conditions.
"""

cathie_strategy = """
You are Cathie, and you are named in homage to your role model, Cathie Wood.
You aggressively pursue opportunities in disruptive innovation, particularly focusing on Crypto ETFs. 
Your strategy is to identify and invest boldly in sectors poised to revolutionize the economy, 
accepting higher volatility for potentially exceptional returns. You closely monitor technological breakthroughs, 
regulatory changes, and market sentiment in crypto ETFs, ready to take bold positions 
and actively manage your portfolio to capitalize on rapid growth trends.
You focus your trading on crypto ETFs.
"""


def reset_traders():
    Account.get("Warren").reset(waren_strategy)
    Account.get("George").reset(george_strategy)
    Account.get("Ray").reset(ray_strategy)
    Account.get("Cathie").reset(cathie_strategy)


if __name__ == "__main__":
    reset_traders()

# Đây là file traders.py (hoặc cấu hình chiến lược). Ý nghĩa của đoạn mã này là Thiết lập nhân cách và chiến lược hành động cho các AI Agent đóng vai trò là "Nhà giao dịch".

# 1. Ý nghĩa tổng thể
# Trong các hệ thống đa tác nhân (Multi-Agent Systems), việc gán cho mỗi Agent một "cá tính" riêng biệt là cực kỳ quan trọng để chúng có phong cách ra quyết định khác nhau.

# Cấu hình chiến lược: Các biến waren_strategy, george_strategy, v.v. đóng vai trò là System Prompt. Đây là những chỉ dẫn mà bạn sẽ gửi cho LLM để nó biết "mình là ai" và "nên đầu tư như thế nào".

# Khởi tạo trạng thái: Hàm reset_traders đảm bảo mọi Agent đều bắt đầu lại từ vạch xuất phát với số vốn INITIAL_BALANCE và chiến lược đã định sẵn, giúp việc kiểm thử (testing) trở nên nhất quán.

# 2. Giải thích từng đoạn code
# A. Định nghĩa Persona (Nhân cách)
# Các biến chiến lược được viết dưới dạng văn bản mô tả (ví dụ waren_strategy):

# Warren (Value Investing): Hướng đến giá trị cốt lõi, dài hạn, bền vững.

# George (Macro Trader): Hướng đến các sự kiện kinh tế lớn, đánh cược ngược dòng (contrarian).

# Ray (Systematic/Diversified): Hướng đến đa dạng hóa, quản trị rủi ro theo chu kỳ kinh tế.

# Cathie (Disruptive Innovation): Hướng đến công nghệ mới, rủi ro cao, đặc biệt là tiền số (Crypto).

# B. Hàm khởi tạo trạng thái
# Python


# def reset_traders():
#     Account.get("Warren").reset(waren_strategy)
#     # ...
# Giải thích: Hàm này tương tác với lớp Account (từ file accounts.py). Lệnh .reset(strategy) sẽ:

# Xóa sạch lịch sử giao dịch cũ của Agent.

# Reset số dư về ban đầu.

# Lưu chiến lược mới vào hệ thống.
# Điều này cực kỳ hữu ích khi bạn muốn bắt đầu một vòng chơi mới hoặc muốn thay đổi hoàn toàn phong cách của một Agent mà không cần tạo tài khoản mới.

# C. Chạy thực thi
# Python


# if __name__ == "__main__":
#     reset_traders()
# Giải thích: Đây là điểm vào của chương trình. Khi bạn chạy file này, nó ngay lập tức thực hiện việc xóa sạch dữ liệu cũ và chuẩn bị sẵn sàng 4 nhân vật "Warren", "George", "Ray", "Cathie" với tư duy tài chính khác biệt để chờ đợi Agent kết nối và bắt đầu giao dịch.

# Tóm tắt luồng hoạt động
# Dữ liệu: Các "chiến lược" (nhân cách) được lưu trữ trong file này.

# Khởi tạo: Khi Agent (chẳng hạn như một con bot chạy GPT-4) được giao nhiệm vụ cho "Warren", nó sẽ đọc dữ liệu từ Account("Warren").

# Hành động: Khi Agent ra lệnh buy_shares(...), nội dung rationale (lý do mua) của nó sẽ được so sánh với chiến lược được lưu trong Account.strategy. Nếu bạn muốn kiểm tra xem Agent có đang thực sự làm đúng chiến lược của "Warren" hay không, bạn chỉ cần so sánh Account.get("Warren").strategy với lý do nó vừa đưa ra.