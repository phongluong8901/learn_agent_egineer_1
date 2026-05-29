from crewai.tools import BaseTool
from typing import Type
from pydantic import BaseModel, Field


class MyCustomToolInput(BaseModel):
    """Input schema for MyCustomTool.""" 
    argument: str = Field(..., description="Description of the argument.")

class MyCustomTool(BaseTool):
    name: str = "Name of my tool"
    description: str = (
        "Clear description for what this tool is useful for, your agent will need this information to use it."
    )
    args_schema: Type[BaseModel] = MyCustomToolInput

    def _run(self, argument: str) -> str:
        return "this is an example of a tool output, ignore it and move along."

# Đây là khung chuẩn để tạo một Custom Tool trong CrewAI. Đây là cách bạn "trao vũ khí" cho các Agent, giúp chúng có thể thực hiện những hành động mà LLM thông thường không làm được (ví dụ: đọc file local, gọi API riêng, hoặc tương tác với cơ sở dữ liệu).

# Dưới đây là giải thích chi tiết về cách các thành phần trong code của bạn vận hành:

# 1. Phân tích cấu trúc
# BaseTool: Lớp cơ sở của CrewAI mà mọi tool tự chế đều phải kế thừa từ đó.

# args_schema (Pydantic Model): Đây là phần quan trọng nhất. Bạn định nghĩa đầu vào ở đây để Agent biết nó cần cung cấp những thông tin gì. Nếu bạn thiếu mô tả (description) cho các trường dữ liệu, Agent sẽ không hiểu cách sử dụng công cụ của bạn.

# name & description: Hai thuộc tính này quyết định việc Agent có "chọn" sử dụng tool của bạn hay không.

# Mẹo: Hãy viết mô tả (description) thật cụ thể, ví dụ: "Dùng tool này khi cần tra cứu giá cổ phiếu trong file CSV..." thay vì viết chung chung.

# _run(): Đây là nơi chứa logic thực thi chính (nơi bạn viết code Python thực tế để xử lý dữ liệu).

# 2. Cách tích hợp vào CrewAI
# Sau khi đã định nghĩa class này, bạn cần đưa nó vào Agent trong file crew.py. Bạn có hai cách: