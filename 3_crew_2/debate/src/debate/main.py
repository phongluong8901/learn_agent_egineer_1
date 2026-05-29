#!/usr/bin/env python
import sys
import warnings

from datetime import datetime

from debate.crew import Debate

warnings.filterwarnings("ignore", category=SyntaxWarning, module="pysbd")

# This main file is intended to be a way for you to run your
# crew locally, so refrain from adding unnecessary logic into this file.
# Replace with inputs you want to test with, it will automatically
# interpolate any tasks and agents information

def run():
    """
    Run the crew.
    """
    inputs = {
        'motion': 'There needs to be strict laws to regulate LLMs',
    }
    
    try:
        result = Debate().crew().kickoff(inputs=inputs)
        print(result.raw)
    except Exception as e:
        raise Exception(f"An error occurred while running the crew: {e}")


# File main.py này là điểm khởi đầu (entry point) để bạn kích hoạt toàn bộ hệ thống. Dưới đây là cách nó vận hành để "châm ngòi" cho đội ngũ AI của bạn:

# 1. Phân tích luồng thực thi
# inputs = {'motion': '...'}: Đây là nơi bạn truyền dữ liệu vào. Biến motion này cực kỳ quan trọng vì nó khớp với các biến {motion} bạn đã đặt trong các file YAML (agents.yaml và tasks.yaml). Khi bạn thay đổi nội dung ở đây, toàn bộ nội dung của các Agent và Task sẽ tự động cập nhật theo ngữ cảnh mới.

# Debate().crew().kickoff(inputs=inputs):

# Debate(): Khởi tạo lớp cấu hình của bạn.

# .crew(): Gọi phương thức đã định nghĩa trong crew.py để dựng lên đội hình.

# .kickoff(inputs=inputs): Đây là lệnh thực thi chính. Nó bắt đầu quá trình xử lý tuần tự mà bạn đã thiết lập (Propose -> Oppose -> Decide).

# print(result.raw): Sau khi toàn bộ các Agent làm việc xong, kết quả cuối cùng của nhiệm vụ cuối cùng (thường là từ judge) sẽ được in ra màn hình.

# 2. Mối quan hệ giữa các thành phần
# Để hiểu cách dữ liệu di chuyển từ main.py vào hệ thống, hãy nhìn vào sơ đồ dòng chảy dữ liệu dưới đây:

# 3. Tại sao file này lại quan trọng?
# Mặc dù trông có vẻ đơn giản, nhưng file này đóng vai trò là "lớp ngăn cách":

# Tách biệt logic: Bạn không bao giờ cần sửa code bên trong crew.py chỉ để thay đổi chủ đề tranh luận. Bạn chỉ cần sửa file main.py này.

# Dễ kiểm thử: Bạn có thể tạo thêm các file main_test.py khác hoặc dùng các tham số dòng lệnh (sys.argv) để chạy cùng một crew với nhiều chủ đề tranh luận khác nhau mà không làm thay đổi cấu trúc dự án.