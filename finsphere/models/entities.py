"""
FinSphere AI - Domain Entity Models
Provides strong typing and data structures for Financial Entities.
"""

from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any
from datetime import datetime

@dataclass
class Account:
    id: str
    name: str
    account_type: str  # 'personal', 'family_parent', 'family_teen', 'business'
    balance: float
    currency: str = "INR"
    monthly_allowance: float = 0.0
    spending_limit: float = 0.0
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())

@dataclass
class Transaction:
    id: str
    account_id: str
    date: str
    description: str
    amount: float  # Positive = income, Negative = expense
    category: str
    type: str  # 'income', 'expense', 'transfer'
    status: str = "completed"  # 'completed', 'pending_approval', 'rejected', 'flagged'
    counterparty: str = ""
    payment_method: str = "UPI"
    is_suspicious: int = 0
    is_duplicate: int = 0
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())

@dataclass
class Budget:
    id: str
    account_id: str
    category: str
    month_year: str  # 'YYYY-MM'
    allocated_amount: float
    spent_amount: float = 0.0

@dataclass
class SavingsGoal:
    id: str
    account_id: str
    title: str
    target_amount: float
    current_amount: float
    target_date: str
    category: str = "General"
    status: str = "active"

@dataclass
class FamilyApproval:
    id: str
    teen_account_id: str
    parent_account_id: str
    amount: float
    description: str
    category: str
    status: str = "pending"  # 'pending', 'approved', 'rejected'
    requested_at: str = field(default_factory=lambda: datetime.now().isoformat())
    reviewed_at: Optional[str] = None
    parent_notes: str = ""

@dataclass
class BusinessInvoice:
    id: str
    account_id: str
    invoice_number: str
    client_name: str
    amount: float
    due_date: str
    issue_date: str
    status: str = "pending"  # 'paid', 'pending', 'overdue'
    type: str = "receivable"  # 'receivable' (incoming), 'payable' (outgoing bill)
    description: str = ""

@dataclass
class BusinessInventory:
    id: str
    account_id: str
    item_name: str
    category: str
    quantity: int
    unit_cost: float
    reorder_level: int = 10
    last_restocked: str = field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d"))

@dataclass
class AIAlert:
    id: str
    account_id: str
    alert_type: str  # 'duplicate', 'suspicious_activity', 'budget_overrun', 'cash_flow_warning', 'saving_tip'
    severity: str    # 'low', 'medium', 'high', 'critical'
    title: str
    message: str
    related_id: str = ""
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    status: str = "active"  # 'active', 'dismissed', 'resolved'
