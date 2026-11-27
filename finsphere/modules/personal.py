"""
FinSphere AI - Personal Finance Module
Manages personal transactions, auto-categorization, monthly budgets,
savings goals, and spending analytics.
"""

from datetime import datetime
from typing import List, Dict, Any, Optional
import uuid

from finsphere.database.db import execute_query, execute_insert
from finsphere.modules.ai_engine import intelligent_categorize, detect_duplicates, detect_anomalies

def get_personal_account(account_id: str = "ACC-PERS-01") -> Optional[Dict[str, Any]]:
    rows = execute_query("SELECT * FROM accounts WHERE id = ?", (account_id,))
    return rows[0] if rows else None

def get_transactions(account_id: str = "ACC-PERS-01", limit: int = 100) -> List[Dict[str, Any]]:
    return execute_query(
        "SELECT * FROM transactions WHERE account_id = ? ORDER BY date DESC LIMIT ?",
        (account_id, limit)
    )

def add_transaction(
    account_id: str,
    description: str,
    amount: float,
    tx_type: str, # 'income' or 'expense'
    category: Optional[str] = None,
    counterparty: str = "",
    payment_method: str = "UPI",
    tx_date: Optional[str] = None
) -> Dict[str, Any]:
    """
    Adds a transaction, applies intelligent categorization if category is not provided,
    updates account balance, and checks for AI flags.
    """
    if not tx_date:
        tx_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
    # Standardize sign: expense must be negative, income positive
    final_amount = -abs(amount) if tx_type == "expense" else abs(amount)
    
    # Auto-categorization
    confidence = 1.0
    if not category or category == "Auto-Detect":
        category, confidence = intelligent_categorize(description, counterparty)
        
    tx_id = f"TX-{uuid.uuid4().hex[:8].upper()}"
    now_str = datetime.now().isoformat()
    
    # Insert transaction
    execute_insert(
        """INSERT INTO transactions 
           (id, account_id, date, description, amount, category, type, status, counterparty, payment_method, is_suspicious, is_duplicate, created_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, 'completed', ?, ?, 0, 0, ?)""",
        (tx_id, account_id, tx_date, description, final_amount, category, tx_type, counterparty, payment_method, now_str)
    )
    
    # Update account balance
    execute_insert(
        "UPDATE accounts SET balance = balance + ? WHERE id = ?",
        (final_amount, account_id)
    )
    
    # Update budget if expense
    if tx_type == "expense":
        current_month = tx_date[:7]
        execute_insert(
            "UPDATE budgets SET spent_amount = spent_amount + ? WHERE account_id = ? AND category = ? AND month_year = ?",
            (abs(amount), account_id, category, current_month)
        )
        
    # Check for immediate duplicates / anomalies
    recent_txs = get_transactions(account_id, limit=20)
    dups = detect_duplicates(recent_txs, hours_window=24)
    for d in dups:
        if d['duplicate_tx']['id'] == tx_id or d['original_tx']['id'] == tx_id:
            execute_insert("UPDATE transactions SET is_duplicate = 1 WHERE id = ?", (tx_id,))
            # Create AI alert
            alt_id = f"ALT-{uuid.uuid4().hex[:6].upper()}"
            execute_insert(
                """INSERT INTO ai_alerts (id, account_id, alert_type, severity, title, message, related_id, created_at, status)
                   VALUES (?, ?, 'duplicate', 'high', 'Duplicate Charge Alert', ?, ?, ?, 'active')""",
                (alt_id, account_id, d['reason'], tx_id, now_str)
            )
            
    return {
        "id": tx_id,
        "amount": final_amount,
        "category": category,
        "confidence": confidence,
        "date": tx_date
    }

def get_budgets(account_id: str = "ACC-PERS-01", month_year: Optional[str] = None) -> List[Dict[str, Any]]:
    if not month_year:
        month_year = datetime.now().strftime("%Y-%m")
    return execute_query(
        "SELECT * FROM budgets WHERE account_id = ? AND month_year = ? ORDER BY allocated_amount DESC",
        (account_id, month_year)
    )

def set_budget(account_id: str, category: str, allocated_amount: float, month_year: Optional[str] = None) -> None:
    if not month_year:
        month_year = datetime.now().strftime("%Y-%m")
    budget_id = f"B-{uuid.uuid4().hex[:6].upper()}"
    
    # Insert or replace
    execute_insert(
        """INSERT INTO budgets (id, account_id, category, month_year, allocated_amount, spent_amount)
           VALUES (?, ?, ?, ?, ?, 0.0)
           ON CONFLICT(account_id, category, month_year) 
           DO UPDATE SET allocated_amount = excluded.allocated_amount""",
        (budget_id, account_id, category, month_year, allocated_amount)
    )

def get_savings_goals(account_id: str = "ACC-PERS-01") -> List[Dict[str, Any]]:
    return execute_query(
        "SELECT * FROM savings_goals WHERE account_id = ? ORDER BY target_date ASC",
        (account_id,)
    )

def add_savings_goal(account_id: str, title: str, target_amount: float, target_date: str, category: str = "General") -> str:
    goal_id = f"G-{uuid.uuid4().hex[:6].upper()}"
    execute_insert(
        """INSERT INTO savings_goals (id, account_id, title, target_amount, current_amount, target_date, category, status)
           VALUES (?, ?, ?, ?, 0.0, ?, ?, 'active')""",
        (goal_id, account_id, title, target_amount, target_date, category)
    )
    return goal_id

def contribute_to_goal(goal_id: str, amount: float, account_id: str) -> None:
    """Transfers funds from account balance into savings goal."""
    execute_insert("UPDATE savings_goals SET current_amount = current_amount + ? WHERE id = ?", (amount, goal_id))
    execute_insert("UPDATE accounts SET balance = balance - ? WHERE id = ?", (amount, account_id))
    
    # Add transaction log for savings transfer
    tx_id = f"TX-SAVE-{uuid.uuid4().hex[:6].upper()}"
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    execute_insert(
        """INSERT INTO transactions (id, account_id, date, description, amount, category, type, status, counterparty, payment_method, is_suspicious, is_duplicate, created_at)
           VALUES (?, ?, ?, 'Contribution to Savings Goal', ?, 'Savings & Investments', 'transfer', 'completed', 'FinSphere Vault', 'Direct Transfer', 0, 0, ?)""",
        (tx_id, account_id, now_str, -amount, now_str)
    )

def get_personal_analytics(account_id: str = "ACC-PERS-01") -> Dict[str, Any]:
    """Computes total income, expenses, category breakdown, and net savings."""
    txs = get_transactions(account_id, limit=200)
    
    total_income = sum(t['amount'] for t in txs if t['amount'] > 0 and t['status'] == 'completed')
    total_expense = sum(abs(t['amount']) for t in txs if t['amount'] < 0 and t['status'] == 'completed')
    net_savings = total_income - total_expense
    
    category_map = {}
    for t in txs:
        if t['amount'] < 0 and t['status'] == 'completed':
            cat = t['category']
            category_map[cat] = category_map.get(cat, 0.0) + abs(t['amount'])
            
    return {
        "total_income": round(total_income, 2),
        "total_expense": round(total_expense, 2),
        "net_savings": round(net_savings, 2),
        "savings_rate_pct": round((net_savings / total_income * 100) if total_income > 0 else 0, 1),
        "category_spending": category_map
    }
