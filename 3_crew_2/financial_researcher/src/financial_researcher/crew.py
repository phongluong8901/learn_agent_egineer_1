# src/financial_researcher/crew.py
from crewai import Agent, Crew, Process, Task             # Import các class cốt lõi từ CrewAI để xây dựng hệ thống
from crewai.project import CrewBase, agent, crew, task    # Import các công cụ trang trí (decorators) giúp cấu trúc code
from crewai_tools import SerperDevTool                    # Import công cụ để cho phép AI tìm kiếm dữ liệu trên Google

@CrewBase                                                 # Khai báo lớp này là một khung dự án (project) của CrewAI
class ResearchCrew():                                     # Định nghĩa lớp ResearchCrew chứa toàn bộ logic của đội ngũ
    """Research crew for comprehensive topic analysis and reporting"""

    @agent                                                # Khai báo hàm dưới đây là một "Tác nhân" (Agent)
    def researcher(self) -> Agent:                        # Hàm tạo Tác nhân Researcher
        return Agent(                                     # Trả về đối tượng Agent đã cấu hình
            config=self.agents_config['researcher'],      # Nạp thông tin role/goal/backstory từ file agents.yaml
            verbose=True,                                 # In nhật ký hoạt động ra màn hình để theo dõi
            tools=[SerperDevTool()]                       # Cấp công cụ tìm kiếm web cho Researcher
        )

    @agent                                                # Khai báo hàm dưới đây là một "Tác nhân" (Agent)
    def analyst(self) -> Agent:                           # Hàm tạo Tác nhân Analyst
        return Agent(                                     # Trả về đối tượng Agent đã cấu hình
            config=self.agents_config['analyst'],         # Nạp thông tin role/goal/backstory từ file agents.yaml
            verbose=True                                  # In nhật ký hoạt động ra màn hình
        )

    @task                                                 # Khai báo hàm dưới đây là một "Nhiệm vụ" (Task)
    def research_task(self) -> Task:                      # Hàm tạo Task nghiên cứu
        return Task(                                      # Trả về đối tượng Task đã cấu hình
            config=self.tasks_config['research_task']     # Nạp mô tả và đầu ra kỳ vọng từ file tasks.yaml
        )

    @task                                                 # Khai báo hàm dưới đây là một "Nhiệm vụ" (Task)
    def analysis_task(self) -> Task:                      # Hàm tạo Task phân tích
        return Task(                                      # Trả về đối tượng Task đã cấu hình
            config=self.tasks_config['analysis_task'],    # Nạp mô tả và đầu ra kỳ vọng từ file tasks.yaml
            output_file='output/report.md'                # Chỉ định nơi lưu báo cáo cuối cùng
        )

    @crew                                                 # Khai báo hàm dưới đây để đóng gói đội ngũ
    def crew(self) -> Crew:                               # Hàm tạo cấu trúc toàn bộ đội ngũ (Crew)
        """Creates the research crew"""
        return Crew(                                      # Trả về một nhóm hoàn chỉnh
            agents=self.agents,                           # Tự động tập hợp tất cả các @agent đã định nghĩa
            tasks=self.tasks,                             # Tự động tập hợp tất cả các @task đã định nghĩa
            process=Process.sequential,                   # Thiết lập quy trình làm việc tuần tự (A xong rồi mới đến B)
            verbose=True,                                 # Bật chế độ hiển thị toàn bộ tiến trình đội ngũ
            tracing=True # Dòng này cực kỳ quan trọng để gửi log lên app.crewai.com
        )