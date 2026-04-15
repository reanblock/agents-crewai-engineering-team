import gradio as gr
from accounts import Account, get_share_price

# Global account instance (single user)
account = None

def create_account(account_id, initial_deposit):
    global account
    try:
        initial_deposit = float(initial_deposit)
        if initial_deposit <= 0:
            return "Error: Initial deposit must be positive"
        account = Account(account_id, initial_deposit)
        return f"Account '{account_id}' created successfully with initial deposit of ${initial_deposit:.2f}"
    except Exception as e:
        return f"Error: {str(e)}"

def deposit_funds(amount):
    global account
    if account is None:
        return "Error: Please create an account first"
    try:
        amount = float(amount)
        account.deposit(amount)
        return f"Successfully deposited ${amount:.2f}. New balance: ${account.current_balance:.2f}"
    except Exception as e:
        return f"Error: {str(e)}"

def withdraw_funds(amount):
    global account
    if account is None:
        return "Error: Please create an account first"
    try:
        amount = float(amount)
        success = account.withdraw(amount)
        if success:
            return f"Successfully withdrew ${amount:.2f}. New balance: ${account.current_balance:.2f}"
        else:
            return f"Error: Insufficient funds. Current balance: ${account.current_balance:.2f}"
    except Exception as e:
        return f"Error: {str(e)}"

def buy_shares(symbol, quantity):
    global account
    if account is None:
        return "Error: Please create an account first"
    try:
        quantity = int(quantity)
        price = get_share_price(symbol)
        if price == 0.0:
            return f"Error: Unknown symbol '{symbol}'. Available: AAPL, TSLA, GOOGL"
        
        total_cost = price * quantity
        success = account.buy_shares(symbol, quantity)
        if success:
            return f"Successfully bought {quantity} shares of {symbol} at ${price:.2f} each. Total: ${total_cost:.2f}. New balance: ${account.current_balance:.2f}"
        else:
            return f"Error: Insufficient funds. Cost: ${total_cost:.2f}, Balance: ${account.current_balance:.2f}"
    except Exception as e:
        return f"Error: {str(e)}"

def sell_shares(symbol, quantity):
    global account
    if account is None:
        return "Error: Please create an account first"
    try:
        quantity = int(quantity)
        price = get_share_price(symbol)
        success = account.sell_shares(symbol, quantity)
        if success:
            total_revenue = price * quantity
            return f"Successfully sold {quantity} shares of {symbol} at ${price:.2f} each. Total: ${total_revenue:.2f}. New balance: ${account.current_balance:.2f}"
        else:
            current_holding = account.holdings.get(symbol, 0)
            return f"Error: Insufficient shares. You have {current_holding} shares of {symbol}"
    except Exception as e:
        return f"Error: {str(e)}"

def view_holdings():
    global account
    if account is None:
        return "Error: Please create an account first"
    
    holdings = account.get_holdings()
    if not holdings:
        return "No shares currently held"
    
    result = "Current Holdings:\n" + "-" * 40 + "\n"
    for symbol, quantity in holdings.items():
        price = get_share_price(symbol)
        value = price * quantity
        result += f"{symbol}: {quantity} shares @ ${price:.2f} = ${value:.2f}\n"
    
    portfolio_value = account.calculate_portfolio_value()
    result += "-" * 40 + "\n"
    result += f"Total Portfolio Value: ${portfolio_value:.2f}\n"
    result += f"Cash Balance: ${account.current_balance:.2f}\n"
    result += f"Total Account Value: ${account.current_balance + portfolio_value:.2f}"
    
    return result

def view_profit_loss():
    global account
    if account is None:
        return "Error: Please create an account first"
    
    profit_loss = account.calculate_profit_loss()
    portfolio_value = account.calculate_portfolio_value()
    total_value = account.current_balance + portfolio_value
    
    result = "Profit/Loss Summary:\n" + "-" * 40 + "\n"
    result += f"Initial Deposit: ${account.initial_deposit:.2f}\n"
    result += f"Current Cash: ${account.current_balance:.2f}\n"
    result += f"Portfolio Value: ${portfolio_value:.2f}\n"
    result += f"Total Value: ${total_value:.2f}\n"
    result += "-" * 40 + "\n"
    
    if profit_loss >= 0:
        result += f"Profit: ${profit_loss:.2f} (+{(profit_loss/account.initial_deposit)*100:.2f}%)"
    else:
        result += f"Loss: ${abs(profit_loss):.2f} ({(profit_loss/account.initial_deposit)*100:.2f}%)"
    
    return result

def view_transactions():
    global account
    if account is None:
        return "Error: Please create an account first"
    
    transactions = account.get_transaction_history()
    if not transactions:
        return "No transactions"
    
    result = "Transaction History:\n" + "=" * 60 + "\n"
    for i, txn in enumerate(transactions, 1):
        result += f"\n{i}. {txn['type'].upper()} - {txn['timestamp']}\n"
        
        if txn['type'] in ['deposit', 'withdrawal']:
            result += f"   Amount: ${txn['amount']:.2f}\n"
        elif txn['type'] == 'buy':
            result += f"   Symbol: {txn['symbol']}, Quantity: {txn['quantity']}\n"
            result += f"   Price: ${txn['price']:.2f}, Total Cost: ${txn['total_cost']:.2f}\n"
        elif txn['type'] == 'sell':
            result += f"   Symbol: {txn['symbol']}, Quantity: {txn['quantity']}\n"
            result += f"   Price: ${txn['price']:.2f}, Total Revenue: ${txn['total_revenue']:.2f}\n"
    
    return result

def get_current_prices():
    result = "Current Share Prices:\n" + "-" * 30 + "\n"
    for symbol in ['AAPL', 'TSLA', 'GOOGL']:
        price = get_share_price(symbol)
        result += f"{symbol}: ${price:.2f}\n"
    return result

# Build Gradio Interface
with gr.Blocks(title="Trading Account Simulator") as demo:
    gr.Markdown("# Trading Account Simulator")
    gr.Markdown("A simple demo for managing a trading account. Available stocks: AAPL, TSLA, GOOGL")
    
    with gr.Tab("Account Setup"):
        gr.Markdown("### Create Account")
        with gr.Row():
            account_id_input = gr.Textbox(label="Account ID", value="USER001")
            initial_deposit_input = gr.Number(label="Initial Deposit ($)", value=10000)
        create_btn = gr.Button("Create Account")
        create_output = gr.Textbox(label="Result", lines=2)
        create_btn.click(create_account, inputs=[account_id_input, initial_deposit_input], outputs=create_output)
    
    with gr.Tab("Deposit/Withdraw"):
        gr.Markdown("### Manage Funds")
        with gr.Row():
            with gr.Column():
                deposit_amount = gr.Number(label="Deposit Amount ($)", value=1000)
                deposit_btn = gr.Button("Deposit")
                deposit_output = gr.Textbox(label="Result", lines=2)
                deposit_btn.click(deposit_funds, inputs=deposit_amount, outputs=deposit_output)
            
            with gr.Column():
                withdraw_amount = gr.Number(label="Withdraw Amount ($)", value=500)
                withdraw_btn = gr.Button("Withdraw")
                withdraw_output = gr.Textbox(label="Result", lines=2)
                withdraw_btn.click(withdraw_funds, inputs=withdraw_amount, outputs=withdraw_output)
    
    with gr.Tab("Trade Shares"):
        gr.Markdown("### Buy/Sell Shares")
        
        price_display = gr.Textbox(label="Current Prices", lines=5, interactive=False)
        refresh_prices_btn = gr.Button("Refresh Prices")
        refresh_prices_btn.click(get_current_prices, outputs=price_display)
        
        with gr.Row():
            with gr.Column():
                gr.Markdown("**Buy Shares**")
                buy_symbol = gr.Textbox(label="Symbol", value="AAPL")
                buy_quantity = gr.Number(label="Quantity", value=10)
                buy_btn = gr.Button("Buy")
                buy_output = gr.Textbox(label="Result", lines=3)
                buy_btn.click(buy_shares, inputs=[buy_symbol, buy_quantity], outputs=buy_output)
            
            with gr.Column():
                gr.Markdown("**Sell Shares**")
                sell_symbol = gr.Textbox(label="Symbol", value="AAPL")
                sell_quantity = gr.Number(label="Quantity", value=5)
                sell_btn = gr.Button("Sell")
                sell_output = gr.Textbox(label="Result", lines=3)
                sell_btn.click(sell_shares, inputs=[sell_symbol, sell_quantity], outputs=sell_output)
    
    with gr.Tab("Portfolio"):
        gr.Markdown("### View Portfolio")
        holdings_btn = gr.Button("View Holdings")
        holdings_output = gr.Textbox(label="Holdings", lines=10)
        holdings_btn.click(view_holdings, outputs=holdings_output)
        
        profit_btn = gr.Button("View Profit/Loss")
        profit_output = gr.Textbox(label="Profit/Loss", lines=10)
        profit_btn.click(view_profit_loss, outputs=profit_output)
    
    with gr.Tab("Transactions"):
        gr.Markdown("### Transaction History")
        transactions_btn = gr.Button("View All Transactions")
        transactions_output = gr.Textbox(label="Transactions", lines=15)
        transactions_btn.click(view_transactions, outputs=transactions_output)

if __name__ == "__main__":
    demo.launch()