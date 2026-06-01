from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task



@CrewBase
class EngineeringTeam():
    """EngineeringTeam crew"""

    agents_config = 'config/agents.yaml'
    tasks_config = 'config/tasks.yaml'

    @agent
    def engineering_lead(self) -> Agent:
        return Agent(
            config=self.agents_config['engineering_lead'],
            verbose=True,
        )

    @agent
    def backend_engineer(self) -> Agent:
        return Agent(
            config=self.agents_config['backend_engineer'],
            verbose=True,
            allow_code_execution=True,
            code_execution_mode="safe",  # Uses Docker for safety
            max_execution_time=500, 
            max_retry_limit=3 
        )
    
    @agent
    def frontend_engineer(self) -> Agent:
        return Agent(
            config=self.agents_config['frontend_engineer'],
            verbose=True,
        )
    
    @agent
    def test_engineer(self) -> Agent:
        return Agent(
            config=self.agents_config['test_engineer'],
            verbose=True,
            allow_code_execution=True,
            code_execution_mode="safe",  # Uses Docker for safety
            max_execution_time=500, 
            max_retry_limit=3 
        )

    @task
    def design_task(self) -> Task:
        return Task(
            config=self.tasks_config['design_task']
        )

    @task
    def code_task(self) -> Task:
        return Task(
            config=self.tasks_config['code_task'],
        )

    @task
    def frontend_task(self) -> Task:
        return Task(
            config=self.tasks_config['frontend_task'],
        )

    @task
    def test_task(self) -> Task:
        return Task(
            config=self.tasks_config['test_task'],
        )   

    @crew
    def crew(self) -> Crew:
        """Creates the research crew"""
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )
    

# Đoạn mã bạn vừa cung cấp chính là hiện thực hóa bằng Python (Code Implementation) cho cấu trúc mà chúng ta đã thảo luận. Đây là cách sử dụng CrewBase - một cơ chế lập trình hướng đối tượng (OOP) của CrewAI để quản lý các thành phần trong dự án một cách chuyên nghiệp.

# Dưới đây là giải thích các điểm mấu chốt trong mã nguồn của bạn:

# 1. Kiến trúc CrewBase (Cơ sở khung)
# Việc sử dụng decorator @CrewBase cho phép bạn đóng gói toàn bộ logic của đội ngũ vào một lớp (class) EngineeringTeam.

# agents_config & tasks_config: Thay vì viết cứng (hardcode) thông tin cấu hình vào file .py, bạn tách chúng ra file YAML (config/agents.yaml, config/tasks.yaml). Điều này giúp bạn chỉnh sửa vai trò, mục tiêu của AI mà không cần can thiệp vào logic code chính.

# 2. Định nghĩa Agent (Tác nhân)
# Các phương thức được đánh dấu @agent khởi tạo các đối tượng Agent. Điểm đáng chú ý trong cấu hình của bạn là việc sử dụng tính năng Code Execution (thực thi mã):

# allow_code_execution=True: Cho phép AI tự viết và chạy code Python để kiểm tra xem nó có hoạt động hay không.

# code_execution_mode="safe": Đây là một thiết lập cực kỳ quan trọng, CrewAI sẽ chạy mã trong một môi trường Docker cô lập. Điều này đảm bảo rằng dù AI có viết code lỗi hay mã độc (ngoài ý muốn), nó cũng không thể gây hại cho máy tính chủ của bạn.

# max_execution_time & max_retry_limit: Đây là các giới hạn an toàn để ngăn AI chạy vòng lặp vô tận hoặc tốn quá nhiều tài nguyên hệ thống.

# 3. Tổ chức Task (Nhiệm vụ)
# Sử dụng decorator @task giúp gắn kết các mô tả công việc (YAML) vào hệ thống. Các task này sẽ được thực thi theo thứ tự bạn đã định nghĩa.

# 4. Quy trình vận hành (Crew)
# Phương thức @crew là "bộ não" điều phối:

# process=Process.sequential: Đây là chìa khóa. Nó ép buộc đội ngũ làm việc theo đúng trình tự:

# Engineering Lead thiết kế xong.

# Backend Engineer lấy thiết kế đó để code.

# Frontend Engineer lấy code backend để dựng UI.

# Test Engineer lấy code backend để kiểm thử.

# Nếu không có sequential, các agent có thể cố gắng làm việc đồng thời, dẫn đến việc thiếu dữ liệu đầu vào (Ví dụ: Frontend bắt đầu khi Backend chưa có class để import).

# Tóm tắt lợi ích của thiết kế này
# Tính cô lập: Việc dùng Docker bảo vệ hệ thống của bạn.

# Tính bảo trì: Thay đổi logic chỉ cần sửa file YAML, thay đổi cấu trúc team chỉ cần sửa file Python.

# Tính hướng đối tượng: Code của bạn rất sạch, dễ mở rộng (ví dụ: bạn có thể thêm một Security_Engineer vào lớp EngineeringTeam sau này mà không làm ảnh hưởng đến các thành phần cũ).