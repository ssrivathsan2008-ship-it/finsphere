"""
FinSphere AI - Family Finance Module
Handles Parent-Teenager relationships, allowance distribution,
per-transaction spending limits, and the approval/rejection lifecycle.
"""

from datetime import datetime
from typing import List, Dict, Any, Optional, Tuple
import uuid

from finsphere.database.db import execute_query, execute_insert
from finsphere.modules.ai_engine import intelligent_categorize

def get_family_accounts() -> Dict[str, Any]:
    parent = execute_query("SELECT * FROM accounts WHERE account_type = 'family_parent'")
    teen = execute_query("SELECT * FROM accounts WHERE account_type = 'family_teen'")
    return {
        "parent": parent[0] if parent else None,
        "teen": teen[0] if teen else None
    }

def update_spending_limit(account_id: str, new_limit: float) -> None:
    execute_insert("UPDATE accounts SET spending_limit = ? WHERE id = ?", (new_limit, account_id))

def update_monthly_allowance(account_id: str, new_allowance: float) -> None:
    execute_insert("UPDATE accounts SET monthly_allowance = ? WHERE id = ?", (new_allowance, account_id))

def disburse_allowance(parent_account_id: str, teen_account_id: str, amount: float) -> None:
    """Transfers allowance from parent to teenager account."""
    execute_insert("UPDATE accounts SET balance = balance - ? WHERE id = ?", (amount, parent_account_id))
    execute_insert("UPDATE accounts SET balance = balance + ? WHERE id = ?", (amount, teen_account_id))
    
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    # Log parent expense
    tx_parent = f"TX-PRNT-{uuid.uuid4().hex[:6].upper()}"
    execute_insert(
        """INSERT INTO transactions (id, account_id, date, description, amount, category, type, status, counterparty, payment_method, is_suspicious, is_duplicate, created_at)
           VALUES (?, ?, ?, 'Teen Allowance Disbursal', ?, 'Family Allowance', 'expense', 'completed', 'Teen Account', 'Internal Transfer', 0, 0, ?)""",
        (tx_parent, parent_account_id, now_str, -amount, now_str)
    )
    # Log teen income
    tx_teen = f"TX-TEEN-{uuid.uuid4().hex[:6].upper()}"
    execute_insert(
        """INSERT INTO transactions (id, account_id, date, description, amount, category, type, status, counterparty, payment_method, is_suspicious, is_duplicate, created_at)
           VALUES (?, ?, ?, 'Monthly Allowance from Parent', ?, 'Allowance', 'income', 'completed', 'Parent Account', 'Internal Transfer', 0, 0, ?)""",
        (tx_teen, teen_account_id, now_str, amount, now_str)
    )

def request_teen_transaction(
    teen_account_id: str,
    parent_account_id: str,
    amount: float,
    description: str,
    category: Optional[str] = None
) -> Tuple[bool, str, str]:
    """
    Evaluates whether teen transaction is below spending limit:
    - If <= spending limit: executes immediately.
    - If > spending limit: generates a Pending Approval request for the parent.
    Returns: (is_executed_immediately, status_message, request_id_or_tx_id)
    """
    teen = execute_query("SELECT * FROM accounts WHERE id = ?", (teen_account_id,))
    if not teen:
        return False, "Teen account not found", ""
        
    teen_data = teen[0]
    limit = teen_data['spending_limit']
    balance = teen_data['balance']
    
    if balance < amount:
        return False, f"Insufficient funds: Teen balance is ₹{balance:,.2f}, requested ₹{amount:,.2f}", ""
        
    if not category or category == "Auto-Detect":
        category, _ = intelligent_categorize(description)
        
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    # 1. Under limit: auto-approve & execute
    if amount <= limit:
        tx_id = f"TX-TEEN-{uuid.uuid4().hex[:6].upper()}"
        execute_insert(
            """INSERT INTO transactions (id, account_id, date, description, amount, category, type, status, counterparty, payment_method, is_suspicious, is_duplicate, created_at)
               VALUES (?, ?, ?, ?, ?, ?, 'expense', 'completed', 'Merchant', 'Card', 0, 0, ?)""",
            (tx_id, teen_account_id, now_str, description, -amount, category, now_str)
        )
        execute_insert("UPDATE accounts SET balance = balance - ? WHERE id = ?", (amount, teen_account_id))
        return True, f"Transaction approved automatically (amount ₹{amount:,.2f} is within limit of ₹{limit:,.2f}).", tx_id
        
    # 2. Over limit: create approval request
    apr_id = f"APR-{uuid.uuid4().hex[:6].upper()}"
    execute_insert(
        """INSERT INTO family_approvals (id, teen_account_id, parent_account_id, amount, description, category, status, requested_at, reviewed_at, parent_notes)
           VALUES (?, ?, ?, ?, ?, ?, 'pending', ?, NULL, '')""",
        (apr_id, teen_account_id, parent_account_id, amount, description, category, now_str)
    )
    
    # Also create pending transaction record
    tx_id = f"TX-TEEN-{uuid.uuid4().hex[:6].upper()}"
    execute_insert(
        """INSERT INTO transactions (id, account_id, date, description, amount, category, type, status, counterparty, payment_method, is_suspicious, is_duplicate, created_at)
           VALUES (?, ?, ?, ?, ?, ?, 'expense', 'pending_approval', 'Merchant', 'Card', 0, 0, ?)""",
        (tx_id, teen_account_id, now_str, description, -amount, category, now_str)
    )
    
    # Also create an AI alert
    alt_id = f"ALT-{uuid.uuid4().hex[:6].upper()}"
    execute_insert(
        """INSERT INTO ai_alerts (id, account_id, alert_type, severity, title, message, related_id, created_at, status)
           VALUES (?, ?, 'budget_overrun', 'medium', 'Parent Approval Required', ?, ?, ?, 'active')""",
        (alt_id, teen_account_id, f"Transaction of ₹{amount:,.2f} for '{description}' exceeds limit (₹{limit:,.2f}).", apr_id, now_str)
    )
    
    return False, f"Transaction exceeds spending limit of ₹{limit:,.2f}. Sent to parent for review.", apr_id

def get_pending_approvals(parent_account_id: str = "ACC-PARENT-01") -> List[Dict[str, Any]]:
    return execute_query(
        "SELECT * FROM family_approvals WHERE parent_account_id = ? AND status = 'pending' ORDER BY requested_at DESC",
        (parent_account_id,)
    )

def review_approval(approval_id: str, action: str, parent_notes: str = "") -> bool:
    """
    Action: 'approved' or 'rejected'.
    If approved, deducts balance and marks transaction completed.
    """
    appr = execute_query("SELECT * FROM family_approvals WHERE id = ?", (approval_id,))
    if not appr:
        return False
        
    approval = appr[0]
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    if action == "approved":
        # Deduct teen balance
        execute_insert("UPDATE accounts SET balance = balance - ? WHERE id = ?", (approval['amount'], approval['teen_account_id']))
        # Update transaction status
        execute_insert(
            "UPDATE transactions SET status = 'completed' WHERE account_id = ? AND description = ? AND status = 'pending_approval'",
            (approval['teen_account_id'], approval['description'])
        )
        execute_insert(
            "UPDATE family_approvals SET status = 'approved', reviewed_at = ?, parent_notes = ? WHERE id = ?",
            (now_str, parent_notes, approval_id)
        )
    elif action == "rejected":
        # Mark transaction rejected
        execute_insert(
            "UPDATE transactions SET status = 'rejected' WHERE account_id = ? AND description = ? AND status = 'pending_approval'",
            (approval['teen_account_id'], approval['description'])
        )
        execute_insert(
            "UPDATE family_approvals SET status = 'rejected', reviewed_at = ?, parent_notes = ? WHERE id = ?",
            (now_str, parent_notes, approval_id)
        )
        
    return True
