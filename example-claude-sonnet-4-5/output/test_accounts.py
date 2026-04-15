import unittest
from datetime import datetime
from accounts import Account, get_share_price


class TestGetSharePrice(unittest.TestCase):
    """Test cases for the get_share_price function."""
    
    def test_get_share_price_aapl(self):
        """Test getting price for AAPL."""
        self.assertEqual(get_share_price('AAPL'), 150.0)
    
    def test_get_share_price_tsla(self):
        """Test getting price for TSLA."""
        self.assertEqual(get_share_price('TSLA'), 200.0)
    
    def test_get_share_price_googl(self):
        """Test getting price for GOOGL."""
        self.assertEqual(get_share_price('GOOGL'), 100.0)
    
    def test_get_share_price_unknown_symbol(self):
        """Test getting price for unknown symbol returns 0.0."""
        self.assertEqual(get_share_price('UNKNOWN'), 0.0)


class TestAccountInitialization(unittest.TestCase):
    """Test cases for Account initialization."""
    
    def test_account_creation(self):
        """Test creating an account with valid parameters."""
        account = Account('ACC001', 10000.0)
        self.assertEqual(account.account_id, 'ACC001')
        self.assertEqual(account.initial_deposit, 10000.0)
        self.assertEqual(account.current_balance, 10000.0)
        self.assertEqual(account.holdings, {})
        self.assertEqual(len(account.transactions), 1)
    
    def test_initial_deposit_transaction(self):
        """Test that initial deposit is recorded as a transaction."""
        account = Account('ACC002', 5000.0)
        self.assertEqual(len(account.transactions), 1)
        self.assertEqual(account.transactions[0]['type'], 'deposit')
        self.assertEqual(account.transactions[0]['amount'], 5000.0)
        self.assertIn('timestamp', account.transactions[0])


class TestAccountDeposit(unittest.TestCase):
    """Test cases for the deposit method."""
    
    def setUp(self):
        """Set up test account."""
        self.account = Account('ACC003', 1000.0)
    
    def test_deposit_positive_amount(self):
        """Test depositing a positive amount."""
        initial_balance = self.account.current_balance
        self.account.deposit(500.0)
        self.assertEqual(self.account.current_balance, initial_balance + 500.0)
        self.assertEqual(len(self.account.transactions), 2)
    
    def test_deposit_records_transaction(self):
        """Test that deposit is recorded in transactions."""
        self.account.deposit(250.0)
        last_transaction = self.account.transactions[-1]
        self.assertEqual(last_transaction['type'], 'deposit')
        self.assertEqual(last_transaction['amount'], 250.0)
    
    def test_deposit_zero_raises_error(self):
        """Test that depositing zero raises ValueError."""
        with self.assertRaises(ValueError):
            self.account.deposit(0)
    
    def test_deposit_negative_raises_error(self):
        """Test that depositing negative amount raises ValueError."""
        with self.assertRaises(ValueError):
            self.account.deposit(-100.0)


class TestAccountWithdraw(unittest.TestCase):
    """Test cases for the withdraw method."""
    
    def setUp(self):
        """Set up test account."""
        self.account = Account('ACC004', 1000.0)
    
    def test_withdraw_sufficient_funds(self):
        """Test withdrawing with sufficient funds."""
        result = self.account.withdraw(500.0)
        self.assertTrue(result)
        self.assertEqual(self.account.current_balance, 500.0)
    
    def test_withdraw_insufficient_funds(self):
        """Test withdrawing with insufficient funds."""
        result = self.account.withdraw(1500.0)
        self.assertFalse(result)
        self.assertEqual(self.account.current_balance, 1000.0)
    
    def test_withdraw_exact_balance(self):
        """Test withdrawing exact balance."""
        result = self.account.withdraw(1000.0)
        self.assertTrue(result)
        self.assertEqual(self.account.current_balance, 0.0)
    
    def test_withdraw_zero(self):
        """Test withdrawing zero returns False."""
        result = self.account.withdraw(0)
        self.assertFalse(result)
    
    def test_withdraw_negative(self):
        """Test withdrawing negative amount returns False."""
        result = self.account.withdraw(-100.0)
        self.assertFalse(result)
    
    def test_withdraw_records_transaction(self):
        """Test that successful withdrawal is recorded."""
        self.account.withdraw(300.0)
        last_transaction = self.account.transactions[-1]
        self.assertEqual(last_transaction['type'], 'withdrawal')
        self.assertEqual(last_transaction['amount'], 300.0)


class TestAccountBuyShares(unittest.TestCase):
    """Test cases for the buy_shares method."""
    
    def setUp(self):
        """Set up test account."""
        self.account = Account('ACC005', 10000.0)
    
    def test_buy_shares_sufficient_funds(self):
        """Test buying shares with sufficient funds."""
        result = self.account.buy_shares('AAPL', 10)
        self.assertTrue(result)
        self.assertEqual(self.account.holdings['AAPL'], 10)
        self.assertEqual(self.account.current_balance, 10000.0 - (150.0 * 10))
    
    def test_buy_shares_insufficient_funds(self):
        """Test buying shares with insufficient funds."""
        result = self.account.buy_shares('AAPL', 100)
        self.assertFalse(result)
        self.assertNotIn('AAPL', self.account.holdings)
        self.assertEqual(self.account.current_balance, 10000.0)
    
    def test_buy_shares_multiple_purchases(self):
        """Test buying same symbol multiple times."""
        self.account.buy_shares('AAPL', 5)
        self.account.buy_shares('AAPL', 3)
        self.assertEqual(self.account.holdings['AAPL'], 8)
    
    def test_buy_shares_different_symbols(self):
        """Test buying different symbols."""
        self.account.buy_shares('AAPL', 5)
        self.account.buy_shares('TSLA', 3)
        self.assertEqual(self.account.holdings['AAPL'], 5)
        self.assertEqual(self.account.holdings['TSLA'], 3)
    
    def test_buy_shares_zero_quantity(self):
        """Test buying zero shares returns False."""
        result = self.account.buy_shares('AAPL', 0)
        self.assertFalse(result)
    
    def test_buy_shares_negative_quantity(self):
        """Test buying negative quantity returns False."""
        result = self.account.buy_shares('AAPL', -5)
        self.assertFalse(result)
    
    def test_buy_shares_unknown_symbol(self):
        """Test buying shares of unknown symbol returns False."""
        result = self.account.buy_shares('UNKNOWN', 10)
        self.assertFalse(result)
    
    def test_buy_shares_records_transaction(self):
        """Test that purchase is recorded in transactions."""
        self.account.buy_shares('AAPL', 5)
        last_transaction = self.account.transactions[-1]
        self.assertEqual(last_transaction['type'], 'buy')
        self.assertEqual(last_transaction['symbol'], 'AAPL')
        self.assertEqual(last_transaction['quantity'], 5)
        self.assertEqual(last_transaction['price'], 150.0)
        self.assertEqual(last_transaction['total_cost'], 750.0)


class TestAccountSellShares(unittest.TestCase):
    """Test cases for the sell_shares method."""
    
    def setUp(self):
        """Set up test account with shares."""
        self.account = Account('ACC006', 10000.0)
        self.account.buy_shares('AAPL', 10)
    
    def test_sell_shares_sufficient_holdings(self):
        """Test selling shares when holding enough."""
        initial_balance = self.account.current_balance
        result = self.account.sell_shares('AAPL', 5)
        self.assertTrue(result)
        self.assertEqual(self.account.holdings['AAPL'], 5)
        self.assertEqual(self.account.current_balance, initial_balance + (150.0 * 5))
    
    def test_sell_shares_all_holdings(self):
        """Test selling all shares removes symbol from holdings."""
        result = self.account.sell_shares('AAPL', 10)
        self.assertTrue(result)
        self.assertNotIn('AAPL', self.account.holdings)
    
    def test_sell_shares_insufficient_holdings(self):
        """Test selling more shares than owned."""
        result = self.account.sell_shares('AAPL', 20)
        self.assertFalse(result)
        self.assertEqual(self.account.holdings['AAPL'], 10)
    
    def test_sell_shares_not_owned(self):
        """Test selling shares not owned."""
        result = self.account.sell_shares('TSLA', 5)
        self.assertFalse(result)
    
    def test_sell_shares_zero_quantity(self):
        """Test selling zero shares returns False."""
        result = self.account.sell_shares('AAPL', 0)
        self.assertFalse(result)
    
    def test_sell_shares_negative_quantity(self):
        """Test selling negative quantity returns False."""
        result = self.account.sell_shares('AAPL', -5)
        self.assertFalse(result)
    
    def test_sell_shares_records_transaction(self):
        """Test that sale is recorded in transactions."""
        self.account.sell_shares('AAPL', 3)
        last_transaction = self.account.transactions[-1]
        self.assertEqual(last_transaction['type'], 'sell')
        self.assertEqual(last_transaction['symbol'], 'AAPL')
        self.assertEqual(last_transaction['quantity'], 3)
        self.assertEqual(last_transaction['price'], 150.0)
        self.assertEqual(last_transaction['total_revenue'], 450.0)


class TestAccountPortfolioValue(unittest.TestCase):
    """Test cases for the calculate_portfolio_value method."""
    
    def setUp(self):
        """Set up test account."""
        self.account = Account('ACC007', 10000.0)
    
    def test_portfolio_value_no_holdings(self):
        """Test portfolio value with no holdings."""
        value = self.account.calculate_portfolio_value()
        self.assertEqual(value, 0.0)
    
    def test_portfolio_value_single_holding(self):
        """Test portfolio value with single holding."""
        self.account.buy_shares('AAPL', 10)
        value = self.account.calculate_portfolio_value()
        self.assertEqual(value, 1500.0)
    
    def test_portfolio_value_multiple_holdings(self):
        """Test portfolio value with multiple holdings."""
        self.account.buy_shares('AAPL', 10)
        self.account.buy_shares('TSLA', 5)
        self.account.buy_shares('GOOGL', 20)
        value = self.account.calculate_portfolio_value()
        self.assertEqual(value, 4500.0)


class TestAccountProfitLoss(unittest.TestCase):
    """Test cases for the calculate_profit_loss method."""
    
    def setUp(self):
        """Set up test account."""
        self.account = Account('ACC008', 10000.0)
    
    def test_profit_loss_no_activity(self):
        """Test profit/loss with no activity."""
        profit_loss = self.account.calculate_profit_loss()
        self.assertEqual(profit_loss, 0.0)
    
    def test_profit_loss_with_profit(self):
        """Test profit/loss with profit scenario."""
        self.account.deposit(1000.0)
        profit_loss = self.account.calculate_profit_loss()
        self.assertEqual(profit_loss, 1000.0)
    
    def test_profit_loss_with_loss(self):
        """Test profit/loss with loss scenario."""
        self.account.withdraw(2000.0)
        profit_loss = self.account.calculate_profit_loss()
        self.assertEqual(profit_loss, -2000.0)
    
    def test_profit_loss_with_holdings(self):
        """Test profit/loss includes portfolio value."""
        self.account.buy_shares('AAPL', 10)
        profit_loss = self.account.calculate_profit_loss()
        self.assertEqual(profit_loss, 0.0)


class TestAccountGetHoldings(unittest.TestCase):
    """Test cases for the get_holdings method."""
    
    def setUp(self):
        """Set up test account."""
        self.account = Account('ACC009', 10000.0)
    
    def test_get_holdings_empty(self):
        """Test get_holdings with no holdings."""
        holdings = self.account.get_holdings()
        self.assertEqual(holdings, {})
    
    def test_get_holdings_with_shares(self):
        """Test get_holdings with shares."""
        self.account.buy_shares('AAPL', 10)
        self.account.buy_shares('TSLA', 5)
        holdings = self.account.get_holdings()
        self.assertEqual(holdings['AAPL'], 10)
        self.assertEqual(holdings['TSLA'], 5)
    
    def test_get_holdings_returns_copy(self):
        """Test that get_holdings returns a copy, not reference."""
        self.account.buy_shares('AAPL', 10)
        holdings = self.account.get_holdings()
        holdings['AAPL'] = 999
        self.assertEqual(self.account.holdings['AAPL'], 10)


class TestAccountGetTransactionHistory(unittest.TestCase):
    """Test cases for the get_transaction_history method."""
    
    def setUp(self):
        """Set up test account."""
        self.account = Account('ACC010', 10000.0)
    
    def test_get_transaction_history_initial(self):
        """Test transaction history has initial deposit."""
        history = self.account.get_transaction_history()
        self.assertEqual(len(history), 1)
        self.assertEqual(history[0]['type'], 'deposit')
    
    def test_get_transaction_history_multiple(self):
        """Test transaction history with multiple transactions."""
        self.account.deposit(500.0)
        self.account.withdraw(200.0)
        self.account.buy_shares('AAPL', 5)
        history = self.account.get_transaction_history()
        self.assertEqual(len(history), 4)
    
    def test_get_transaction_history_returns_copy(self):
        """Test that get_transaction_history returns a copy."""
        history = self.account.get_transaction_history()
        history.append({'type': 'fake'})
        self.assertEqual(len(self.account.transactions), 1)


class TestAccountIntegration(unittest.TestCase):
    """Integration tests for complete account workflows."""
    
    def test_complete_trading_workflow(self):
        """Test a complete trading workflow."""
        account = Account('ACC011', 10000