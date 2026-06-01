from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task



@CrewBase
class Coder():
    """Coder crew"""

    agents_config = 'config/agents.yaml'
    tasks_config = 'config/tasks.yaml'

    # One click install for Docker Desktop:
    #https://docs.docker.com/desktop/

    @agent
    def coder(self) -> Agent:
        return Agent(
            config=self.agents_config['coder'],
            verbose=True,
            allow_code_execution=True,
            code_execution_mode="safe",  # Uses Docker for safety
            max_execution_time=30, 
            max_retry_limit=3 
    )


    @task
    def coding_task(self) -> Task:
        return Task(
            config=self.tasks_config['coding_task'],
        )


    @crew
    def crew(self) -> Crew:
        """Creates the Coder crew"""


        return Crew(
            agents=self.agents, 
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )

# Đây là đoạn mã Python hoàn chỉnh sử dụng Decorator (@agent, @task, @crew) của CrewAI để định nghĩa một quy trình làm việc tự động. Đoạn mã này đóng vai trò là "bộ não" điều phối, kết nối các cấu hình YAML bạn đã tạo trước đó vào một hệ thống chạy được.

# Giải thích các thành phần chính trong code:
# @CrewBase: Đây là một decorator của CrewAI giúp tự động hóa việc quản lý cấu hình. Nó giúp kết nối file Python này với các file .yaml nằm trong thư mục config/.

# @agent def coder(self):

# config=self.agents_config['coder']: Lấy thông tin về role, goal, backstory từ file agents.yaml.

# allow_code_execution=True: Đây là tính năng mạnh mẽ nhất. Agent này không chỉ "nói" về code mà còn có thể thực thi (chạy) code Python ngay lập tức.

# code_execution_mode="safe": Agent sẽ chạy code bên trong môi trường Docker tách biệt. Điều này bảo vệ máy tính của bạn khỏi các đoạn mã độc hại hoặc lỗi vô tình làm hỏng hệ thống.

# @task def coding_task(self):

# Nó map (ánh xạ) nhiệm vụ từ file tasks.yaml vào class này.

# @crew def crew(self):

# Đây là "nhạc trưởng". Nó gom tất cả các Agent và Task lại, thiết lập Process.sequential (quy trình tuần tự - làm xong task này mới sang task kia).

# Sơ đồ luồng hoạt động của hệ thống này
# Tóm tắt quy trình:
# Khi bạn gọi hàm crew().kickoff(inputs={'assignment': 'Viết game rắn săn mồi'}), hệ thống sẽ:

# Khởi tạo: Đọc file YAML để biết Agent coder là ai và nhiệm vụ coding_task là gì.

# Lập kế hoạch: Dựa trên backstory và goal, Agent sẽ tự lập kế hoạch.

# Thực thi: Với allow_code_execution=True, nó sẽ tạo ra file script, dùng Docker để chạy, kiểm tra lỗi, sửa code nếu cần (nhờ max_retry_limit=3).

# Hoàn thành: Lưu kết quả vào file output/code_and_output.txt như bạn đã cấu hình.

# Một lưu ý nhỏ:
# Vì bạn đã để code_execution_mode="safe", hãy chắc chắn rằng bạn đã cài đặt và mở Docker Desktop trên máy tính trước khi chạy đoạn code này. Nếu không, Agent sẽ không thể thực thi code và sẽ báo lỗi kết nối Docker.