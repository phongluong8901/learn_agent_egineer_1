from polygon import RESTClient
from dotenv import load_dotenv
import os
from datetime import datetime
import random
from database import write_market, read_market
from functools import lru_cache
from datetime import timezone

load_dotenv(override=True)

polygon_api_key = os.getenv("POLYGON_API_KEY")
polygon_plan = os.getenv("POLYGON_PLAN")

is_paid_polygon = polygon_plan == "paid"
is_realtime_polygon = polygon_plan == "realtime"


def is_market_open() -> bool:
    client = RESTClient(polygon_api_key)
    market_status = client.get_market_status()
    return market_status.market == "open"


def get_all_share_prices_polygon_eod() -> dict[str, float]:
    """With much thanks to student Reema R. for fixing the timezone issue with this!"""
    client = RESTClient(polygon_api_key)

    probe = client.get_previous_close_agg("SPY")[0]
    last_close = datetime.fromtimestamp(probe.timestamp / 1000, tz=timezone.utc).date()

    results = client.get_grouped_daily_aggs(last_close, adjusted=True, include_otc=False)
    return {result.ticker: result.close for result in results}


@lru_cache(maxsize=2)
def get_market_for_prior_date(today):
    market_data = read_market(today)
    if not market_data:
        market_data = get_all_share_prices_polygon_eod()
        write_market(today, market_data)
    return market_data


def get_share_price_polygon_eod(symbol) -> float:
    today = datetime.now().date().strftime("%Y-%m-%d")
    market_data = get_market_for_prior_date(today)
    return market_data.get(symbol, 0.0)


def get_share_price_polygon_min(symbol) -> float:
    client = RESTClient(polygon_api_key)
    result = client.get_snapshot_ticker("stocks", symbol)
    return result.min.close or result.prev_day.close


def get_share_price_polygon(symbol) -> float:
    if is_paid_polygon:
        return get_share_price_polygon_min(symbol)
    else:
        return get_share_price_polygon_eod(symbol)


def get_share_price(symbol) -> float:
    if polygon_api_key:
        try:
            return get_share_price_polygon(symbol)
        except Exception as e:
            print(f"Was not able to use the polygon API due to {e}; using a random number")
    return float(random.randint(1, 100))


# Đây là file market.py. Ý nghĩa của file này là Lớp dữ liệu nguồn (Data Provider). Nó đóng vai trò kết nối hệ thống của bạn với thế giới bên ngoài (thị trường chứng khoán thật) thông qua dịch vụ Polygon.io.

# 1. Ý nghĩa tổng thể
# Đây là nơi hệ thống "nói chuyện" với dữ liệu thực tế:

# Kết nối API: Sử dụng RESTClient để lấy giá cổ phiếu.

# Cơ chế dự phòng (Fallback): Nếu API gặp lỗi (ví dụ: hết hạn mức gọi API, mất kết nối), hệ thống sẽ không bị treo mà tự động sinh ra giá ngẫu nhiên (random.randint).

# Tối ưu hóa (Caching): Sử dụng lru_cache và read_market để tránh gọi API quá nhiều lần, giúp tiết kiệm chi phí và tăng tốc độ xử lý.

# 2. Giải thích từng đoạn code
# A. Cấu hình và Trạng thái
# Python


# is_paid_polygon = polygon_plan == "paid"
# # ...
# Ý nghĩa: Kiểm tra loại gói dịch vụ bạn đang dùng để chọn cách lấy dữ liệu phù hợp.

# Giải thích: Gói trả phí (paid) cho phép gọi API lấy dữ liệu theo phút (min), trong khi gói miễn phí (EOD - End of Day) chỉ có dữ liệu cuối ngày.

# B. Các hàm lấy giá (Core Logic)
# get_share_price_polygon_eod: Lấy dữ liệu cuối ngày (End of Day). Nó lấy tất cả giá cổ phiếu của toàn thị trường trong 1 ngày, lưu vào DB (write_market), giúp bạn không phải gọi API hàng nghìn lần cho mỗi mã cổ phiếu.

# get_share_price_polygon_min: Lấy dữ liệu thời gian thực (real-time snapshot). Đây là cách lấy giá chính xác theo phút dành cho tài khoản trả phí.

# C. Chiến lược chuyển đổi (Abstraction)
# Python


# def get_share_price(symbol) -> float:
#     if polygon_api_key:
#         try:
#             return get_share_price_polygon(symbol)
#         except Exception as e:
#             # Dự phòng
#             return float(random.randint(1, 100))
# Ý nghĩa: Đây là hàm "đầu ra" duy nhất mà các file khác (như accounts.py) gọi tới. Nó bao bọc toàn bộ logic phức tạp bên trong.

# Giải thích: Nếu API Polygon hoạt động, nó trả về giá thật. Nếu có bất kỳ lỗi nào xảy ra (mạng yếu, sai mã, hết tiền trong tài khoản API), nó sẽ dùng hàm random để giả lập giá. Điều này giúp ứng dụng vẫn chạy được để bạn test logic mà không bị gián đoạn.

# Tóm tắt luồng hoạt động
# Yêu cầu: Một file khác (ví dụ: accounts.py) gọi get_share_price("AAPL").

# Lựa chọn: Hàm get_share_price kiểm tra xem bạn có API Key không.

# Thực thi:

# Nếu dùng gói trả phí -> Gọi API thời gian thực.

# Nếu dùng gói miễn phí -> Kiểm tra DB xem đã lấy dữ liệu EOD hôm nay chưa. Nếu chưa -> Gọi API tải toàn bộ bảng giá và lưu vào DB.

# Dự phòng: Nếu có lỗi trong quá trình này -> Trả về một con số ngẫu nhiên.

# Lưu ý quan trọng cho bạn:
# lru_cache(maxsize=2): Cực kỳ hữu ích! Nó giữ 2 lần gọi dữ liệu gần nhất của get_market_for_prior_date trong bộ nhớ RAM. Điều này giúp máy tính của bạn phản hồi cực nhanh khi AI Agent truy vấn giá liên tục trong một phiên làm việc.

# Bạn đang sử dụng dotenv để bảo mật POLYGON_API_KEY. Hãy chắc chắn file .env của bạn không bao giờ bị đưa lên GitHub (bạn đã có .gitignore chưa?).