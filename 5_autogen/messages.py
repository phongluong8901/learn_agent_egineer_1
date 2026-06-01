from dataclasses import dataclass
from autogen_core import AgentId
import glob
import os


import random

@dataclass
class Message:
    content: str


def find_recipient() -> AgentId:
    try:
        agent_files = glob.glob("agent*.py")
        agent_names = [os.path.splitext(file)[0] for file in agent_files]
        agent_names.remove("agent")
        agent_name = random.choice(agent_names)
        print(f"Selecting agent for refinement: {agent_name}")
        return AgentId(agent_name, "default")
    except Exception as e:
        print(f"Exception finding recipient: {e}")
        return AgentId("agent1", "default")

# Đoạn code này đóng vai trò là hệ thống quản lý tin nhắn và định tuyến (Message Routing & Discovery) trong dự án của bạn. Nó đảm bảo các tác tử có thể tìm thấy nhau để cộng tác.

# Dưới đây là giải thích chi tiết:

# 1. Định nghĩa dữ liệu (@dataclass)
# @dataclass class Message: Đây là một cách tối giản để tạo cấu trúc dữ liệu. Thay vì viết một class phức tạp, nó định nghĩa một khung tin nhắn đơn giản chỉ chứa nội dung (content). Đây là định dạng chung mà tất cả các tác tử trong hệ thống của bạn sử dụng để giao tiếp.

# 2. Logic tìm kiếm "đồng nghiệp" (find_recipient)
# Hàm này giải quyết bài toán: "Tôi là một tác tử, tôi muốn gửi ý tưởng cho một ai đó khác, nhưng tôi không biết ai đang tồn tại".

# glob.glob("agent*.py"): Hệ thống quét toàn bộ thư mục hiện tại để tìm tất cả các file bắt đầu bằng "agent" và kết thúc bằng ".py". Điều này giúp nó nhận diện được tất cả các tác tử đã được Creator tạo ra trước đó.

# Lọc bỏ bản gốc: agent_names.remove("agent") đảm bảo tác tử không gửi ý tưởng cho chính cái "khuôn mẫu" gốc (template), mà chỉ gửi cho các tác tử cụ thể đã được tùy chỉnh.

# Chọn ngẫu nhiên: random.choice(agent_names) chọn một tác tử bất kỳ từ danh sách đã tìm thấy. Điều này tạo ra tính ngẫu hứng và phi tập trung trong hệ thống – bạn không cần chỉ định rõ ai sẽ nhận tin, hệ thống tự tìm người nhận.

# Định dạng AgentId: Cuối cùng, nó trả về một AgentId (định danh tác tử của AutoGen). Đây là "địa chỉ" cần thiết để framework có thể gửi tin nhắn đến đúng đích trong runtime.

# Tại sao phần code này quan trọng?
# Khả năng mở rộng (Scalability): Nếu bạn tạo thêm 100 tác tử mới, glob sẽ tự động phát hiện tất cả chúng mà không cần bạn phải cập nhật danh sách thủ công trong code.

# Tính linh hoạt: Việc sử dụng random.choice tạo ra một môi trường "peer-to-peer" (ngang hàng). Ý tưởng kinh doanh của bạn sẽ được "va chạm" với các góc nhìn khác nhau một cách ngẫu nhiên, giúp ý tưởng trở nên đa dạng và được tinh chỉnh tốt hơn.

# Xử lý lỗi (Robustness): Khối try-except rất quan trọng. Nếu chẳng may hệ thống chưa có tác tử nào hoặc xảy ra lỗi đọc file, nó sẽ rơi vào trường hợp mặc định (agent1), giúp hệ thống không bị treo (crash).
