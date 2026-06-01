#!/usr/bin/env python                                     # Chỉ định hệ thống chạy bằng trình thông dịch Python
import os                                                 # Import thư viện hệ điều hành để quản lý tệp tin/thư mục
from financial_researcher.crew import ResearchCrew        # Import lớp ResearchCrew từ file crew.py đã tạo trước đó

# Create output directory if it doesn't exist
os.makedirs('output', exist_ok=True)                      # Đảm bảo thư mục 'output' tồn tại để lưu báo cáo, tránh lỗi

def run():                                                # Định nghĩa hàm chính để chạy quy trình
    """                                                   
    Run the research crew.                                
    """
    inputs = {                                            # Khai báo các tham biến sẽ truyền vào hệ thống
        'company': 'Apple'                                # Đặt giá trị cho biến {company} đã dùng trong YAML
    }

    # Create and run the crew
    result = ResearchCrew().crew().kickoff(inputs=inputs) # Khởi tạo đội ngũ và truyền inputs vào để bắt đầu quá trình

    # Print the result
    print("\n\n=== FINAL REPORT ===\n\n")                 # In tiêu đề để phân tách kết quả trên màn hình terminal
    print(result.raw)                                     # In nội dung thô (raw) của báo cáo đã được AI tạo ra

    print("\n\nReport has been saved to output/report.md")# Thông báo cho người dùng biết file đã được lưu thành công

if __name__ == "__main__":                                # Kiểm tra nếu file được chạy trực tiếp (không phải import)
    run()                                                 # Gọi hàm run() để bắt đầu