from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task
from crewai_tools import SerperDevTool
from pydantic import BaseModel, Field
from typing import List
from .tools.push_tool2 import PushNotificationTool

# Cấu trúc dữ liệu Pydantic
class TrendingCompany(BaseModel):
    """ A company that is in the news and attracting attention """
    name: str = Field(description="Company name")
    ticker: str = Field(description="Stock ticker symbol")
    reason: str = Field(description="Reason this company is trending in the news")

class TrendingCompanyList(BaseModel):
    """ List of multiple trending companies that are in the news """
    companies: List[TrendingCompany] = Field(description="List of companies trending in the news")

class TrendingCompanyResearch(BaseModel):
    """ Detailed research on a company """
    name: str = Field(description="Company name")
    market_position: str = Field(description="Current market position and competitive analysis")
    future_outlook: str = Field(description="Future outlook and growth prospects")
    investment_potential: str = Field(description="Investment potential and suitability for investment")

class TrendingCompanyResearchList(BaseModel):
    """ A list of detailed research on all the companies """
    research_list: List[TrendingCompanyResearch] = Field(description="Comprehensive research on all trending companies")

@CrewBase
class StockPicker():
    """StockPicker crew"""

    agents_config = 'config/agents.yaml'
    tasks_config = 'config/tasks.yaml'

    @agent
    def trending_company_finder(self) -> Agent:
        return Agent(config=self.agents_config['trending_company_finder'],
                     tools=[SerperDevTool()], memory=True)
    
    @agent
    def financial_researcher(self) -> Agent:
        return Agent(config=self.agents_config['financial_researcher'], 
                     tools=[SerperDevTool()], memory=True)

    @agent
    def stock_picker(self) -> Agent:
        return Agent(config=self.agents_config['stock_picker'], 
                     tools=[PushNotificationTool()], memory=True)
    
    @task
    def find_trending_companies(self) -> Task:
        return Task(
            config=self.tasks_config['find_trending_companies'],
            output_pydantic=TrendingCompanyList,
        )

    @task
    def research_trending_companies(self) -> Task:
        return Task(
            config=self.tasks_config['research_trending_companies'],
            output_pydantic=TrendingCompanyResearchList,
        )

    @task
    def pick_best_company(self) -> Task:
        return Task(
            config=self.tasks_config['pick_best_company'],
        )

    @crew
    def crew(self) -> Crew:
        """Creates the StockPicker crew"""
        manager = Agent(
            config=self.agents_config['manager'],
            allow_delegation=True
        )
            
        return Crew(
            agents=self.agents,
            tasks=self.tasks, 
            process=Process.hierarchical,
            verbose=True,
            manager_agent=manager,
            memory=True,  # Hệ thống tự động quản lý bộ nhớ, không gây lỗi import
            tracing=True
        )
# Đây là file cấu hình chính (thường là crew.py hoặc main.py) của dự án CrewAI của bạn. Nó định nghĩa toàn bộ kiến trúc hệ thống, từ cấu trúc dữ liệu, các tác nhân (Agent), nhiệm vụ (Task), cho đến hệ thống trí nhớ (Memory).

# Dưới đây là giải thích từng phần:

# 1. Cấu trúc dữ liệu (Pydantic Models)
# Đoạn code đầu tiên định nghĩa các class (TrendingCompany, TrendingCompanyList, v.v.) bằng Pydantic.

# Mục đích: Ép buộc các Agent phải trả về dữ liệu đúng định dạng (JSON). Nếu Agent trả về văn bản tự do, hệ thống sẽ tự động ép kiểu về dạng này. Điều này giúp Task 2 và 3 nhận được dữ liệu "sạch" từ Task trước đó.

# 2. Định nghĩa Agent và Task (@CrewBase)
# Phần này liên kết cấu hình từ file .yaml vào code Python:

# Agent: Bạn gán các công cụ (SerperDevTool cho tìm kiếm, PushNotificationTool cho thông báo) và bật memory=True.

# Task: Bạn sử dụng output_pydantic để chỉ định kết quả đầu ra của mỗi Task phải tuân thủ các Model đã định nghĩa ở phần 1.

# 3. Cấu hình Crew (Bộ não vận hành)
# Đây là phần quan trọng nhất:

# Manager Agent: Bạn sử dụng Process.hierarchical (Quy trình phân cấp). Hệ thống sẽ tạo một "Manager" (người quản lý). Các Agent không làm việc song song mà chờ Manager điều phối. Manager có quyền allow_delegation=True (tự động phân công nhiệm vụ cho người khác).

# Memory (Bộ nhớ): Hệ thống của bạn có 3 tầng bộ nhớ:

# Long-term Memory (LTMSQLiteStorage): Lưu trữ thông tin bền vững vào file .db, giúp AI "nhớ" kết quả các phiên làm việc trước đó.

# Short-term Memory (RAGStorage): Sử dụng Google text-embedding-004 để lưu ngữ cảnh hiện tại. Khi AI quên thông tin cũ, nó sẽ truy vấn vào đây để tìm lại.

# Entity Memory (EntityMemory): Lưu trữ các "thực thể" (ví dụ: tên công ty Apple, giá cổ phiếu, v.v.) để Agent hiểu rõ các đối tượng nó đang làm việc cùng là gì.

# Tóm tắt luồng hoạt động:
# Manager tiếp nhận yêu cầu (sector).

# Manager phân công trending_company_finder tìm thông tin (dùng Serper).

# Kết quả được lưu vào Memory và chuyển cho financial_researcher.

# financial_researcher phân tích sâu (dùng Serper).

# stock_picker đưa ra quyết định và dùng PushNotificationTool gửi tin nhắn cho bạn.

# Tất cả quá trình này đều được lưu lại trong bộ nhớ (SQLite và RAG) để nếu bạn chạy lại yêu cầu tương tự, AI sẽ thông minh hơn nhờ bộ nhớ cũ.

# Điểm lưu ý: Dự án của bạn đang cấu hình rất chuyên nghiệp với hệ thống trí nhớ 3 lớp. Điều này rất tốt cho các hệ thống phân tích tài chính vì nó tránh việc AI bị "quên" các thông tin quan trọng mà nó đã tìm ra ở bước 1 khi thực hiện bước 3.