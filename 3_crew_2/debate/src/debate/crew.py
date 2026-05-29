from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task


@CrewBase
class Debate():
    """Debate crew"""


    agents_config = 'config/agents.yaml'
    tasks_config = 'config/tasks.yaml'

    @agent
    def debater(self) -> Agent:
        return Agent(
            config=self.agents_config['debater'],
            verbose=True
        )

    @agent
    def judge(self) -> Agent:
        return Agent(
            config=self.agents_config['judge'],
            verbose=True
        )

    @task
    def propose(self) -> Task:
        return Task(
            config=self.tasks_config['propose'],
        )

    @task
    def oppose(self) -> Task:
        return Task(
            config=self.tasks_config['oppose'],
        )

    @task
    def decide(self) -> Task:
        return Task(
            config=self.tasks_config['decide'],
        )


    @crew
    def crew(self) -> Crew:
        """Creates the Debate crew"""

        return Crew(
            agents=self.agents, # Automatically created by the @agent decorator
            tasks=self.tasks, # Automatically created by the @task decorator
            process=Process.sequential,
            verbose=True,
        )


# File crew.py này là "bộ não" điều phối toàn bộ dự án của bạn. Nó sử dụng các Decorators của CrewAI để biến những cấu hình YAML đơn thuần thành một hệ thống tác nhân AI có thể thực thi được.

# Dưới đây là cách mà file này "ghép nối" mọi thứ lại với nhau:

# 1. Cơ chế @CrewBase
# Decorator này biến class Debate của bạn thành một đối tượng quản lý chuyên dụng. Nó tự động nạp các file YAML (agents_config và tasks_config) để hệ thống biết chính xác cần tìm thông tin mô tả agent và task ở đâu.

# 2. Các Decorators @agent và @task
# Thay vì bạn phải tạo thủ công từng đối tượng Agent hay Task, các decorator này làm việc đó cho bạn:

# Tự động ánh xạ: Chúng tìm kiếm khóa tương ứng (ví dụ: debater trong YAML) và khởi tạo đối tượng Agent hoặc Task của CrewAI.

# Quản lý danh sách: Mọi thứ được khai báo với @agent sẽ tự động được đưa vào thuộc tính self.agents, và các task sẽ vào self.tasks.

# 3. Phân tích hàm @crew (Trọng tâm)
# Đây là nơi bạn "khởi binh":

# agents=self.agents: Đội ngũ nhân sự của bạn (Debater và Judge).

# tasks=self.tasks: Danh sách công việc (Propose, Oppose, Decide).

# process=Process.sequential: Đây là chìa khóa logic. Với thiết lập này, các task sẽ chạy theo thứ tự:

# propose (Debater làm)

# oppose (Debater làm)

# decide (Judge làm)
# Nếu một task bị lỗi hoặc không xong, task sau sẽ không chạy.

# Mối quan hệ giữa các thành phần
# Để bạn dễ hình dung cách CrewAI vận hành nội bộ:

# Một vài lưu ý nhỏ cho code của bạn:
# Thiếu tools: Hiện tại các Agent của bạn chưa có công cụ (tools). Nếu bạn muốn chúng có khả năng tìm kiếm Google hoặc đọc file, bạn cần truyền tham số tools=[...] vào bên trong hàm Agent(...).

# Sử dụng cùng 1 Agent: Vì propose và oppose đều dùng chung Agent debater, bạn cần lưu ý rằng Agent này sẽ "quên" vai trò cũ khi sang task mới trừ khi bạn cấu hình để nó ghi nhớ ngữ cảnh.

# Đường dẫn file: Đảm bảo thư mục config/ nằm cùng cấp với file crew.py này.