from enum import Enum

css = """
.positive-pnl {
    color: green !important;
    font-weight: bold;
}
.positive-bg {
    background-color: green !important;
    font-weight: bold;
}
.negative-bg {
    background-color: red !important;
    font-weight: bold;
}
.negative-pnl {
    color: red !important;
    font-weight: bold;
}
.dataframe-fix-small .table-wrap {
min-height: 150px;
max-height: 150px;
}
.dataframe-fix .table-wrap {
min-height: 200px;
max-height: 200px;
}
footer{display:none !important}
"""


js = """
function refresh() {
    const url = new URL(window.location);

    if (url.searchParams.get('__theme') !== 'dark') {
        url.searchParams.set('__theme', 'dark');
        window.location.href = url.href;
    }
}
"""

class Color(Enum):
    RED = "#dd0000"
    GREEN = "#00dd00"
    YELLOW = "#dddd00"
    BLUE = "#0000ee"
    MAGENTA = "#aa00dd"
    CYAN = "#00dddd"
    WHITE = "#87CEEB"

# Đoạn code này là một file cấu hình giao diện (thường được đặt tên là ui_config.py hoặc tương tự), được thiết kế để tùy chỉnh giao diện người dùng cho ứng dụng, có thể là một dashboard sử dụng thư viện như Streamlit hoặc các framework Python hỗ trợ hiển thị dữ liệu dạng bảng.

# 1. Ý nghĩa tổng thể
# Đoạn code này không xử lý logic tính toán, mà tập trung vào "Trải nghiệm người dùng" (User Experience - UX):

# Tạo phong cách (CSS): Định nghĩa cách hiển thị cho lãi/lỗ (PnL) để người dùng dễ dàng phân biệt bằng màu sắc.

# Tự động hóa giao diện (JS): Ép buộc giao diện phải luôn ở chế độ "Dark Mode" (nền tối).

# Quản lý bảng màu (Enum): Cung cấp một tập hợp các mã màu chuẩn để sử dụng nhất quán trong toàn bộ ứng dụng.

# 2. Giải thích chi tiết từng phần
# A. Định nghĩa CSS (css)
# CSS


# .positive-pnl { color: green !important; ... }
# .negative-pnl { color: red !important; ... }
# Ý nghĩa: Định nghĩa các lớp (class) CSS để highlight dữ liệu.

# Giải thích:

# Các lớp positive-pnl/positive-bg (xanh) và negative-pnl/negative-bg (đỏ) giúp người dùng ngay lập tức biết được tài khoản đang lãi hay lỗ mà không cần đọc con số.

# !important được sử dụng để đảm bảo quy định về màu sắc này đè lên các thiết lập mặc định của framework.

# Các lớp .dataframe-fix... giúp kiểm soát chiều cao của bảng dữ liệu, tránh trường hợp bảng quá dài làm hỏng giao diện trang.

# footer{display:none !important}: Xóa bỏ phần chân trang (thường là logo của framework), tạo cảm giác ứng dụng trông chuyên nghiệp và "thửa riêng" hơn.

# B. Định nghĩa JavaScript (js)
# JavaScript


# function refresh() {
#     const url = new URL(window.location);
#     if (url.searchParams.get('__theme') !== 'dark') {
#         url.searchParams.set('__theme', 'dark');
#         window.location.href = url.href;
#     }
# }
# Ý nghĩa: Ép buộc trang web hiển thị chế độ nền tối (Dark Mode).

# Giải thích: Đây là một thủ thuật (hack) nhỏ. Khi trang web tải lên, nó kiểm tra tham số URL. Nếu chưa có tham số __theme=dark, nó sẽ tự động thêm vào và tải lại trang. Dark Mode thường là lựa chọn tối ưu cho các dashboard tài chính vì giúp giảm mỏi mắt khi theo dõi biểu đồ lâu.

# C. Quản lý màu sắc (Color Enum)
# Python


# class Color(Enum):
#     RED = "#dd0000"
#     ...
# Ý nghĩa: Định nghĩa một "bảng màu chuẩn" cho hệ thống.

# Giải thích: Việc sử dụng Enum (Enumeration) giúp bạn không phải nhớ các mã màu Hex (như #dd0000) mỗi khi muốn vẽ biểu đồ hay kẻ bảng. Bạn chỉ cần gọi Color.RED, giúp code sạch hơn và tránh sai sót khi gõ mã màu.

# Tóm tắt vai trò trong hệ thống:
# Tính nhất quán: Dù bạn có tạo ra hàng chục trang báo cáo khác nhau, chỉ cần import file này, tất cả các biểu đồ và bảng dữ liệu sẽ có cùng một phong cách chuyên nghiệp.

# Dễ dàng bảo trì: Nếu bạn muốn đổi màu đỏ từ #dd0000 sang một tông đỏ nhạt hơn, bạn chỉ cần sửa ở một nơi duy nhất (tại class Color).