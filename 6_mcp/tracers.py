from agents import TracingProcessor, Trace, Span
from database import write_log
import secrets
import string

ALPHANUM = string.ascii_lowercase + string.digits 

def make_trace_id(tag: str) -> str:
    """
    Return a string of the form 'trace_<tag><random>',
    where the total length after 'trace_' is 32 chars.
    """
    tag += "0"
    pad_len = 32 - len(tag)
    random_suffix = ''.join(secrets.choice(ALPHANUM) for _ in range(pad_len))
    return f"trace_{tag}{random_suffix}"

class LogTracer(TracingProcessor):

    def get_name(self, trace_or_span: Trace | Span) -> str | None:
        trace_id = trace_or_span.trace_id
        name = trace_id.split("_")[1]
        if '0' in name:
            return name.split("0")[0]
        else:
            return None

    def on_trace_start(self, trace) -> None:
        name = self.get_name(trace)
        if name:
            write_log(name, "trace", f"Started: {trace.name}")

    def on_trace_end(self, trace) -> None:
        name = self.get_name(trace)
        if name:
            write_log(name, "trace", f"Ended: {trace.name}")

    def on_span_start(self, span) -> None:
        name = self.get_name(span)
        type = span.span_data.type if span.span_data else "span"
        if name:
            message = "Started"
            if span.span_data:
                if span.span_data.type:
                    message += f" {span.span_data.type}"
                if hasattr(span.span_data, "name") and span.span_data.name:
                    message += f" {span.span_data.name}"
                if hasattr(span.span_data, "server") and span.span_data.server:
                    message += f" {span.span_data.server}"
            if span.error:
                message += f" {span.error}"
            write_log(name, type, message)

    def on_span_end(self, span) -> None:
        name = self.get_name(span)
        type = span.span_data.type if span.span_data else "span"
        if name:
            message = "Ended"
            if span.span_data:
                if span.span_data.type:
                    
                    message += f" {span.span_data.type}"
                if hasattr(span.span_data, "name") and span.span_data.name:
                    message += f" {span.span_data.name}"
                if hasattr(span.span_data, "server") and span.span_data.server:
                    message += f" {span.span_data.server}"
            if span.error:
                message += f" {span.error}"
            write_log(name, type, message)

    def force_flush(self) -> None:
        pass

    def shutdown(self) -> None:
        pass

# Đây là file cuối cùng trong chuỗi bài học về hệ thống Agent của Ed Donner, tập trung vào Khả năng quan sát (Observability) thông qua cơ chế Tracing.

# 1. Ý nghĩa tổng thể
# Trong các hệ thống AI Agent phức tạp, việc biết "tại sao Agent đưa ra quyết định đó" hoặc "nó đã gọi công cụ nào và gặp lỗi ở đâu" là cực kỳ khó khăn nếu chỉ nhìn vào code. LogTracer đóng vai trò là một "Hộp đen" (Flight Recorder):

# Theo dõi hành trình: Ghi lại mọi bước đi của Agent từ lúc bắt đầu (trace) đến từng hành động cụ thể (span).

# Lưu vết: Sử dụng database.py để lưu lại nhật ký vào cơ sở dữ liệu accounts.db, giúp bạn có thể truy xuất lại lịch sử hành động của bất kỳ Agent nào sau khi chúng đã chạy xong.

# 2. Giải thích từng đoạn code
# A. Tạo ID định danh (make_trace_id)
# Python


# def make_trace_id(tag: str) -> str:
#     tag += "0"
#     pad_len = 32 - len(tag)
#     random_suffix = ''.join(secrets.choice(ALPHANUM) for _ in range(pad_len))
#     return f"trace_{tag}{random_suffix}"
# Ý nghĩa: Tạo ra một mã định danh duy nhất (Unique ID) cho mỗi "phiên làm việc" của Agent.

# Giải thích: Mã này được cấu trúc để chứa thông tin tag (tên Agent). Việc có mã này giúp hệ thống biết chính xác hành động này thuộc về "Warren", "George", hay "Cathie" khi lưu vào log.

# B. Lớp LogTracer (Trình ghi vết)
# Đây là một lớp kế thừa từ TracingProcessor (của framework agents). Nó tự động nhận các tín hiệu khi một công việc bắt đầu hoặc kết thúc:

# get_name: Hàm "giải mã". Nó lấy trace_id, tách lấy phần tên Agent ra để biết log này cần được ghi vào tài khoản của ai.

# on_trace_start / on_trace_end: Ghi lại thời điểm bắt đầu và kết thúc toàn bộ chu trình suy luận của Agent.

# on_span_start / on_span_end: Đây là phần quan trọng nhất. Một span đại diện cho một hành động nhỏ (ví dụ: gọi API lấy giá cổ phiếu, gọi công cụ buy_shares).

# Nó thu thập các thông tin như type (loại công cụ), name (tên công cụ), server (server nào thực thi) và quan trọng nhất là span.error (nếu có lỗi xảy ra).

# Sau đó, nó gọi write_log để lưu mọi thông tin này vào cơ sở dữ liệu.

# 3. Tại sao file này lại quan trọng?
# Gỡ lỗi (Debugging): Nếu Agent không mua được cổ phiếu, bạn không cần đoán mò. Bạn chỉ cần mở bảng logs trong SQLite, lọc theo name của Agent đó và tìm xem bước span nào bị error.

# Minh bạch hóa (Transparency): Bạn sẽ thấy được:

# Agent đã thực hiện bao nhiêu bước suy luận.

# Nó đã gọi công cụ gì.

# Kết quả trả về từ công cụ là gì.

# Phân tích hành vi: Bằng cách nhìn vào các log này, bạn có thể thấy Agent nào thường xuyên gọi lại một công cụ (ví dụ: cứ tìm giá cổ phiếu mãi), từ đó tối ưu hóa lại hệ thống.

# Tóm tắt luồng hoạt động
# Khởi chạy: Agent bắt đầu một trace với make_trace_id.

# Theo dõi: Mọi hành động (bắt đầu gọi công cụ, hoàn thành công cụ) được LogTracer bắt lấy.

# Lưu trữ: Mọi chi tiết được đẩy vào write_log (nằm trong database.py).

# Kiểm tra: Người dùng (bạn) có thể mở file accounts.db ra để xem toàn bộ lịch sử hoạt động của Agent một cách rõ ràng.