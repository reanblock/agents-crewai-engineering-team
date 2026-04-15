from datetime import datetime
from typing import Dict, List, Optional


def get_share_price(symbol: str) -> float:
    """
    Test implementation that returns fixed prices for specific symbols.
    
    Args:
        symbol: The stock symbol
        
    Returns:
        The current price of the share
    """
    prices = {
        'AAPL': 150.0,
        'TSLA': 200.0,
        'GOOGL': 100.0
    }
    return prices.get(symbol, 0.0)


class Account:
    """
    Represents a user's trading account for a trading simulation platform.
    """
    
    def __init__(self, account_id: str, initial_deposit: float) -> None:
        """
        Initialize the account with an ID and initial deposit.
        
        Args:
            account_id: A unique identifier for the account
            initial_deposit: The initial amount deposited into the account
        """
        self.account_id = account_id
        self.initial_deposit = initial_deposit
        self.current_balance = initial_deposit
        self.holdings: Dict[str, int] = {}
        self.transactions: List[Dict] = []
        
        # Record initial deposit as a transaction
        self.transactions.append({
            'type': 'deposit',
            'amount': initial_deposit,
            'timestamp': datetime.now().isoformat()
        })
    
    def deposit(self, amount: float) -> None:
        """
        Add funds to the account.
        
        Args:
            amount: The amount to deposit
        """
        if amount <= 0:
            raise ValueError("Deposit amount must be positive")
            
        self.current_balance += amount
        self.transactions.append({
            'type': 'deposit',
            'amount': amount,
            'timestamp': datetime.now().isoformat()
        })
    
    def withdraw(self, amount: float) -> bool:
        """
        Attempt to withdraw funds from the account.
        
        Args:
            amount: The amount to withdraw
            
        Returns:
            True if successful, False if insufficient funds
        """
        if amount <= 0:
            return False
            
        if self.current_balance >= amount:
            self.current_balance -= amount
            self.transactions.append({
                'type': 'withdrawal',
                'amount': amount,
                'timestamp': datetime.now().isoformat()
            })
            return True
        return False
    
    def buy_shares(self, symbol: str, quantity: int) -> bool:
        """
        Record a purchase of shares if sufficient funds are available.
        
        Args:
            symbol: The stock symbol
            quantity: The number of shares to buy
            
        Returns:
            True if successful, False if insufficient funds
        """
        if quantity <= 0:
            return False
            
        price = get_share_price(symbol)
        if price == 0.0:
            return False
            
        total_cost = price * quantity
        
        if self.current_balance >= total_cost:
            self.current_balance -= total_cost
            
            # Update holdings
            if symbol in self.holdings:
                self.holdings[symbol] += quantity
            else:
                self.holdings[symbol] = quantity
            
            # Record transaction
            self.transactions.append({
                'type': 'buy',
                'symbol': symbol,
                'quantity': quantity,
                'price': price,
                'total_cost': total_cost,
                'timestamp': datetime.now().isoformat()
            })
            return True
        return False
    
    def sell_shares(self, symbol: str, quantity: int) -> bool:
        """
        Record a sale of shares if the user has enough shares.
        
        Args:
            symbol: The stock symbol
            quantity: The number of shares to sell
            
        Returns:
            True if successful, False if insufficient shares
        """
        if quantity <= 0:
            return False
            
        if symbol not in self.holdings or self.holdings[symbol] < quantity:
            return False
            
        price = get_share_price(symbol)
        if price == 0.0:
            return False
            
        total_revenue = price * quantity
        
        # Update holdings
        self.holdings[symbol] -= quantity
        if self.holdings[symbol] == 0:
            del self.holdings[symbol]
        
        # Update balance
        self.current_balance += total_revenue
        
        # Record transaction
        self.transactions.append({
            'type': 'sell',
            'symbol': symbol,
            'quantity': quantity,
            'price': price,
            'total_revenue': total_revenue,
            'timestamp': datetime.now().isoformat()
        })
        return True
    
    def calculate_portfolio_value(self) -> float:
        """
        Calculate the current value of all shares held.
        
        Returns:
            The total value of the portfolio
        """
        portfolio_value = 0.0
        for symbol, quantity in self.holdings.items():
            price = get_share_price(symbol)
            portfolio_value += price * quantity
        return portfolio_value
    
    def calculate_profit_loss(self) -> float:
        """
        Calculate the profit or loss compared to the initial deposit.
        
        Returns:
            The profit (positive) or loss (negative) amount
        """
        current_total = self.current_balance + self.calculate_portfolio_value()
        return current_total - self.initial_deposit
    
    def get_holdings(self) -> dict:
        """
        Get a snapshot of current holdings.
        
        Returns:
            A dictionary of symbol: quantity pairs
        """
        return self.holdings.copy()
    
    def get_transaction_history(self) -> list:
        """
        Get the chronological list of all transactions.
        
        Returns:
            A list of transaction records
        """
        return self.transactions.copy()