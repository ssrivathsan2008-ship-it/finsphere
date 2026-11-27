"""
FinSphere AI - Small Business Finance Module
Provides enterprise-grade small business financial controls:
- Sales & revenue tracking
- Inventory expenses, unit economics & reorder level management
- Pending payments (Accounts Receivable & Accounts Payable)
- Cash-flow monitoring & historical aggregation
- Cash-flow forecasting integration
"""

from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional, Tuple
from collections import defaultdict
import uuid

from finsphere.database.db import execute_query, execute_insert
from finsphere.modules.ai_engine import forecast_cash_flow

def get_business_account(account_id: str = "ACC-BIZ-01") -> Optional[Dict[str, Any]]:
    rows = execute_query("SELECT * FROM accounts WHERE id = ?", (account_id,))
    return rows[0] if rows else None

def get_business_transactions(account_id: str = "ACC-BIZ-01", limit: int = 100) -> List[Dict[str, Any]]:
    return execute_query(
        "SELECT * FROM transactions WHERE account_id = ? ORDER BY date DESC LIMIT ?",
        (account_id, limit)
    )

def record_sale(
    account_id: str,
    client_name: str,
    amount: float,
    description: str,
    category: str = "Client Revenue",
    payment_method: str = "Bank Transfer"
) -> str:
    tx_id = f"TX-BIZ-{uuid.uuid4().hex[:6].upper()}"
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    execute_insert(
        """INSERT INTO transactions (id, account_id, date, description, amount, category, type, status, counterparty, payment_method, is_suspicious, is_duplicate, created_at)
           VALUES (?, ?, ?, ?, ?, ?, 'income', 'completed', ?, ?, 0, 0, ?)""",
        (tx_id, account_id, now_str, description, abs(amount), category, client_name, payment_method, now_str)
    )
    execute_insert("UPDATE accounts SET balance = balance + ? WHERE id = ?", (abs(amount), account_id))
    return tx_id

def record_inventory_expense(
    account_id: str,
    item_name: str,
    category: str,
    quantity: int,
    unit_cost: float,
    supplier_name: str
) -> str:
    """Records an inventory purchase, updates stock quantity, and records an expense."""
    total_cost = quantity * unit_cost
    now_date = datetime.now().strftime("%Y-%m-%d")
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    # 1. Update or Insert Inventory Item
    existing = execute_query(
        "SELECT id, quantity FROM business_inventory WHERE account_id = ? AND item_name = ?",
        (account_id, item_name)
    )
    if existing:
        execute_insert(
            "UPDATE business_inventory SET quantity = quantity + ?, unit_cost = ?, last_restocked = ? WHERE id = ?",
            (quantity, unit_cost, now_date, existing[0]['id'])
        )
    else:
        inv_id = f"INV-ITM-{uuid.uuid4().hex[:6].upper()}"
        execute_insert(
            """INSERT INTO business_inventory (id, account_id, item_name, category, quantity, unit_cost, reorder_level, last_restocked)
               VALUES (?, ?, ?, ?, ?, ?, 10, ?)""",
            (inv_id, account_id, item_name, category, quantity, unit_cost, now_date)
        )
        
    # 2. Record Transaction
    tx_id = f"TX-INV-{uuid.uuid4().hex[:6].upper()}"
    execute_insert(
        """INSERT INTO transactions (id, account_id, date, description, amount, category, type, status, counterparty, payment_method, is_suspicious, is_duplicate, created_at)
           VALUES (?, ?, ?, ?, ?, 'Inventory', 'expense', 'completed', ?, 'Bank Transfer', 0, 0, ?)""",
        (tx_id, account_id, now_str, f"Restocked {quantity}x {item_name}", -total_cost, supplier_name, now_str)
    )
    execute_insert("UPDATE accounts SET balance = balance - ? WHERE id = ?", (total_cost, account_id))
    return tx_id

def get_inventory_items(account_id: str = "ACC-BIZ-01") -> List[Dict[str, Any]]:
    return execute_query("SELECT * FROM business_inventory WHERE account_id = ? ORDER BY quantity ASC", (account_id,))

def get_invoices(account_id: str = "ACC-BIZ-01", inv_type: Optional[str] = None) -> List[Dict[str, Any]]:
    if inv_type:
        return execute_query(
            "SELECT * FROM business_invoices WHERE account_id = ? AND type = ? ORDER BY due_date ASC",
            (account_id, inv_type)
        )
    return execute_query(
        "SELECT * FROM business_invoices WHERE account_id = ? ORDER BY due_date ASC",
        (account_id,)
    )

def create_invoice(
    account_id: str,
    invoice_number: str,
    client_name: str,
    amount: float,
    due_date: str,
    inv_type: str = "receivable",
    description: str = ""
) -> str:
    inv_id = f"INV-{uuid.uuid4().hex[:6].upper()}"
    issue_date = datetime.now().strftime("%Y-%m-%d")
    execute_insert(
        """INSERT INTO business_invoices (id, account_id, invoice_number, client_name, amount, due_date, issue_date, status, type, description)
           VALUES (?, ?, ?, ?, ?, ?, ?, 'pending', ?, ?)""",
        (inv_id, account_id, invoice_number, client_name, amount, due_date, issue_date, inv_type, description)
    )
    return inv_id

def mark_invoice_paid(invoice_id: str) -> bool:
    inv_rows = execute_query("SELECT * FROM business_invoices WHERE id = ?", (invoice_id,))
    if not inv_rows:
        return False
        
    inv = inv_rows[0]
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    execute_insert("UPDATE business_invoices SET status = 'paid' WHERE id = ?", (invoice_id,))
    
    # Update account balance & post transaction
    amt = inv['amount']
    if inv['type'] == 'receivable':
        execute_insert("UPDATE accounts SET balance = balance + ? WHERE id = ?", (amt, inv['account_id']))
        tx_id = f"TX-INV-PD-{uuid.uuid4().hex[:6].upper()}"
        execute_insert(
            """INSERT INTO transactions (id, account_id, date, description, amount, category, type, status, counterparty, payment_method, is_suspicious, is_duplicate, created_at)
               VALUES (?, ?, ?, ?, ?, 'Client Revenue', 'income', 'completed', ?, 'Wire Transfer', 0, 0, ?)""",
            (tx_id, inv['account_id'], now_str, f"Payment received for {inv['invoice_number']}", amt, inv['client_name'], now_str)
        )
    else: # payable
        execute_insert("UPDATE accounts SET balance = balance - ? WHERE id = ?", (amt, inv['account_id']))
        tx_id = f"TX-BILL-PD-{uuid.uuid4().hex[:6].upper()}"
        execute_insert(
            """INSERT INTO transactions (id, account_id, date, description, amount, category, type, status, counterparty, payment_method, is_suspicious, is_duplicate, created_at)
               VALUES (?, ?, ?, ?, ?, 'Operations', 'expense', 'completed', ?, 'Bank Transfer', 0, 0, ?)""",
            (tx_id, inv['account_id'], now_str, f"Settled invoice {inv['invoice_number']}", -amt, inv['client_name'], now_str)
        )
    return True

def get_cash_flow_metrics(account_id: str = "ACC-BIZ-01") -> Dict[str, Any]:
    """Computes total revenue, expenses, pending receivables, payables, and historical daily flows."""
    txs = get_business_transactions(account_id, limit=300)
    invoices = get_invoices(account_id)
    
    total_sales = sum(t['amount'] for t in txs if t['amount'] > 0 and t['status'] == 'completed')
    total_expenses = sum(abs(t['amount']) for t in txs if t['amount'] < 0 and t['status'] == 'completed')
    net_profit = total_sales - total_expenses
    
    pending_receivables = sum(i['amount'] for i in invoices if i['type'] == 'receivable' and i['status'] in ('pending', 'overdue'))
    pending_payables = sum(i['amount'] for i in invoices if i['type'] == 'payable' and i['status'] in ('pending', 'overdue'))
    overdue_receivables = sum(i['amount'] for i in invoices if i['type'] == 'receivable' and i['status'] == 'overdue')
    
    # Aggregate daily net cash flows for forecasting
    daily_flows = defaultdict(float)
    for t in txs:
        if t['status'] == 'completed':
            date_key = t['date'][:10]
            daily_flows[date_key] += t['amount']
            
    # Sort by date
    sorted_daily = sorted(daily_flows.items(), key=lambda x: x[0])
    
    # Get current balance
    acc = get_business_account(account_id)
    curr_balance = acc['balance'] if acc else 0.0
    
    # Compute 30-day forecast
    forecast_data = forecast_cash_flow(sorted_daily, curr_balance, days_ahead=30)
    
    return {
        "current_balance": curr_balance,
        "total_sales": round(total_sales, 2),
        "total_expenses": round(total_expenses, 2),
        "net_profit": round(net_profit, 2),
        "pending_receivables": round(pending_receivables, 2),
        "pending_payables": round(pending_payables, 2),
        "overdue_receivables": round(overdue_receivables, 2),
        "historical_daily_flows": sorted_daily,
        "forecast_30d": forecast_data
    }
