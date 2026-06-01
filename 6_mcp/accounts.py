from pydantic import BaseModel
import json
from dotenv import load_dotenv
from datetime import datetime
from market import get_share_price
from database import write_account, read_account, write_log

load_dotenv(override=True)

INITIAL_BALANCE = 10_000.0
SPREAD = 0.002


class Transaction(BaseModel):
    symbol: str
    quantity: int
    price: float
    timestamp: str
    rationale: str

    def total(self) -> float:
        return self.quantity * self.price
    
    def __repr__(self):
        return f"{abs(self.quantity)} shares of {self.symbol} at {self.price} each."


class Account(BaseModel):
    name: str
    balance: float
    strategy: str
    holdings: dict[str, int]
    transactions: list[Transaction]
    portfolio_value_time_series: list[tuple[str, float]]

    @classmethod
    def get(cls, name: str):
        fields = read_account(name.lower())
        if not fields:
            fields = {
                "name": name.lower(),
                "balance": INITIAL_BALANCE,
                "strategy": "",
                "holdings": {},
                "transactions": [],
                "portfolio_value_time_series": []
            }
            write_account(name, fields)
        return cls(**fields)
    
    
    def save(self):
        write_account(self.name.lower(), self.model_dump())

    def reset(self, strategy: str):
        self.balance = INITIAL_BALANCE
        self.strategy = strategy
        self.holdings = {}
        self.transactions = []
        self.portfolio_value_time_series = []
        self.save()

    def deposit(self, amount: float):
        """ Deposit funds into the account. """
        if amount <= 0:
            raise ValueError("Deposit amount must be positive.")
        self.balance += amount
        print(f"Deposited ${amount}. New balance: ${self.balance}")
        self.save()

    def withdraw(self, amount: float):
        """ Withdraw funds from the account, ensuring it doesn't go negative. """
        if amount > self.balance:
            raise ValueError("Insufficient funds for withdrawal.")
        self.balance -= amount
        print(f"Withdrew ${amount}. New balance: ${self.balance}")
        self.save()

    def buy_shares(self, symbol: str, quantity: int, rationale: str) -> str:
        """ Buy shares of a stock if sufficient funds are available. """
        price = get_share_price(symbol)
        buy_price = price * (1 + SPREAD)
        total_cost = buy_price * quantity
        
        if total_cost > self.balance:
            raise ValueError("Insufficient funds to buy shares.")
        elif price==0:
            raise ValueError(f"Unrecognized symbol {symbol}")
        
        # Update holdings
        self.holdings[symbol] = self.holdings.get(symbol, 0) + quantity
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        # Record transaction
        transaction = Transaction(symbol=symbol, quantity=quantity, price=buy_price, timestamp=timestamp, rationale=rationale)
        self.transactions.append(transaction)
        
        # Update balance
        self.balance -= total_cost
        self.save()
        write_log(self.name, "account", f"Bought {quantity} of {symbol}")
        return "Completed. Latest details:\n" + self.report()

    def sell_shares(self, symbol: str, quantity: int, rationale: str) -> str:
        """ Sell shares of a stock if the user has enough shares. """
        if self.holdings.get(symbol, 0) < quantity:
            raise ValueError(f"Cannot sell {quantity} shares of {symbol}. Not enough shares held.")
        
        price = get_share_price(symbol)
        sell_price = price * (1 - SPREAD)
        total_proceeds = sell_price * quantity
        
        # Update holdings
        self.holdings[symbol] -= quantity
        
        # If shares are completely sold, remove from holdings
        if self.holdings[symbol] == 0:
            del self.holdings[symbol]
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        # Record transaction
        transaction = Transaction(symbol=symbol, quantity=-quantity, price=sell_price, timestamp=timestamp, rationale=rationale)  # negative quantity for sell
        self.transactions.append(transaction)

        # Update balance
        self.balance += total_proceeds
        self.save()
        write_log(self.name, "account", f"Sold {quantity} of {symbol}")
        return "Completed. Latest details:\n" + self.report()

    def calculate_portfolio_value(self):
        """ Calculate the total value of the user's portfolio. """
        total_value = self.balance
        for symbol, quantity in self.holdings.items():
            total_value += get_share_price(symbol) * quantity
        return total_value

    def calculate_profit_loss(self, portfolio_value: float):
        """ Calculate profit or loss from the initial spend. """
        initial_spend = sum(transaction.total() for transaction in self.transactions)
        return portfolio_value - initial_spend - self.balance

    def get_holdings(self):
        """ Report the current holdings of the user. """
        return self.holdings

    def get_profit_loss(self):
        """ Report the user's profit or loss at any point in time. """
        return self.calculate_profit_loss()

    def list_transactions(self):
        """ List all transactions made by the user. """
        return [transaction.model_dump() for transaction in self.transactions]
    
    def report(self) -> str:
        """ Return a json string representing the account.  """
        portfolio_value = self.calculate_portfolio_value()
        self.portfolio_value_time_series.append((datetime.now().strftime("%Y-%m-%d %H:%M:%S"), portfolio_value))
        self.save()
        pnl = self.calculate_profit_loss(portfolio_value)
        data = self.model_dump()
        data["total_portfolio_value"] = portfolio_value
        data["total_profit_loss"] = pnl
        write_log(self.name, "account", f"Retrieved account details")
        return json.dumps(data)
    
    def get_strategy(self) -> str:
        """ Return the strategy of the account """
        write_log(self.name, "account", f"Retrieved strategy")
        return self.strategy
    
    def change_strategy(self, strategy: str) -> str:
        """ At your discretion, if you choose to, call this to change your investment strategy for the future """
        self.strategy = strategy
        self.save()
        write_log(self.name, "account", f"Changed strategy")
        return "Changed strategy"

# Example of usage:
if __name__ == "__main__":
    account = Account("John Doe")
    account.deposit(1000)
    account.buy_shares("AAPL", 5)
    account.sell_shares("AAPL", 2)
    print(f"Current Holdings: {account.get_holdings()}")
    print(f"Total Portfolio Value: {account.calculate_portfolio_value()}")
    print(f"Profit/Loss: {account.get_profit_loss()}")
    print(f"Transactions: {account.list_transactions()}")


# Đoạn code này định nghĩa mô hình dữ liệu và logic nghiệp vụ cho một ứng dụng mô phỏng giao dịch chứng khoán. Nó sử dụng thư viện Pydantic để đảm bảo dữ liệu luôn đúng định dạng (type safety) và lưu trữ trạng thái người dùng vào cơ sở dữ liệu.

# Dưới đây là ý nghĩa chi tiết từng phần:

# 1. Ý nghĩa tổng thể
# Đây là "bộ não" quản lý tài sản của người dùng. Hệ thống này cho phép AI Agent:

# Theo dõi tiền mặt và số lượng cổ phiếu.

# Thực hiện mua/bán (với chi phí chênh lệch SPREAD).

# Lưu trữ lịch sử giao dịch.

# Tính toán giá trị danh mục và lợi nhuận/thua lỗ (PnL).

# 2. Giải thích từng thành phần
# A. Khai báo dữ liệu (Transaction & Account)
# Transaction: Lưu lại chi tiết một lần giao dịch (mã cổ phiếu, số lượng, giá, thời gian, lý do).

# Account: Lưu trữ trạng thái toàn bộ của người dùng (tên, số dư, chiến lược, danh mục cổ phiếu đang giữ, lịch sử giao dịch). Việc kế thừa từ BaseModel của Pydantic giúp việc chuyển đổi sang JSON/Dictionary trở nên cực kỳ dễ dàng.

# B. Cơ chế quản lý dữ liệu (Persistence)
# Python


# @classmethod
# def get(cls, name: str):
#     fields = read_account(name.lower())
#     # Nếu không tìm thấy, tạo tài khoản mới với số dư mặc định 10.000
#     if not fields: ...
#     return cls(**fields)
# Ý nghĩa: Đây là mẫu thiết kế Factory. Thay vì tạo object bằng Account(...), ta gọi Account.get(name). Nếu người dùng đã có tài khoản, nó tải từ DB; nếu chưa, nó khởi tạo tài khoản mới.

# C. Các hàm giao dịch (Logic chính)
# buy_shares / sell_shares:

# Kiểm tra: Kiểm tra xem người dùng có đủ tiền (để mua) hoặc đủ cổ phiếu (để bán) hay không.

# Tính toán giá: Áp dụng SPREAD (0.2%) vào giá thị trường. Mua thì giá cao hơn một chút, bán thì giá thấp hơn một chút – điều này mô phỏng thực tế phí giao dịch hoặc độ chênh lệch cung cầu.

# Cập nhật: Tự động trừ/cộng tiền trong balance và cập nhật holdings.

# D. Hàm tính toán báo cáo
# Python


# def report(self) -> str:
#     portfolio_value = self.calculate_portfolio_value()
#     # ...
#     data["total_portfolio_value"] = portfolio_value
#     return json.dumps(data)
# Ý nghĩa: Đây là hàm quan trọng nhất để giao tiếp với AI. Nó tổng hợp dữ liệu, tính toán PnL (lợi nhuận/thua lỗ) thời gian thực và trả về một chuỗi JSON để AI có thể đọc và hiểu tình trạng tài khoản hiện tại.

# Tóm tắt luồng hoạt động
# Khởi tạo: Account.get("TenNguoiDung") lấy dữ liệu cũ hoặc tạo mới.

# Tương tác: Gọi buy_shares(...) hoặc sell_shares(...). Mỗi lần gọi, hệ thống sẽ:

# Kiểm tra tính hợp lệ.

# Thực hiện thay đổi tài sản.

# Lưu log bằng write_log.

# Tự động lưu trạng thái mới vào DB qua self.save().

# Báo cáo: Gọi report() để lấy toàn bộ dữ liệu dưới dạng JSON (thường dùng để gửi cho LLM phân tích).