"""
FinSphere AI - Database Management Layer
Handles SQLite initialization, connection pooling, schema migrations, and queries.
"""

import sqlite3
import os
from contextlib import contextmanager
from typing import Generator, List, Dict, Any, Optional

DB_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
DB_PATH = os.path.join(DB_DIR, "finsphere.db")

SCHEMA_SQL = """
PRAGMA journal_mode=WAL;
PRAGMA foreign_keys=ON;

CREATE TABLE IF NOT EXISTS accounts (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    account_type TEXT NOT NULL, -- 'personal', 'family_parent', 'family_teen', 'business'
    balance REAL NOT NULL DEFAULT 0.0,
    currency TEXT NOT NULL DEFAULT 'INR',
    monthly_allowance REAL NOT NULL DEFAULT 0.0,
    spending_limit REAL NOT NULL DEFAULT 0.0,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS transactions (
    id TEXT PRIMARY KEY,
    account_id TEXT NOT NULL,
    date TEXT NOT NULL,
    description TEXT NOT NULL,
    amount REAL NOT NULL,
    category TEXT NOT NULL,
    type TEXT NOT NULL, -- 'income', 'expense', 'transfer'
    status TEXT NOT NULL DEFAULT 'completed', -- 'completed', 'pending_approval', 'rejected', 'flagged'
    counterparty TEXT DEFAULT '',
    payment_method TEXT DEFAULT 'UPI',
    is_suspicious INTEGER DEFAULT 0,
    is_duplicate INTEGER DEFAULT 0,
    created_at TEXT NOT NULL,
    FOREIGN KEY(account_id) REFERENCES accounts(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS budgets (
    id TEXT PRIMARY KEY,
    account_id TEXT NOT NULL,
    category TEXT NOT NULL,
    month_year TEXT NOT NULL, -- 'YYYY-MM'
    allocated_amount REAL NOT NULL,
    spent_amount REAL NOT NULL DEFAULT 0.0,
    FOREIGN KEY(account_id) REFERENCES accounts(id) ON DELETE CASCADE,
    UNIQUE(account_id, category, month_year)
);

CREATE TABLE IF NOT EXISTS savings_goals (
    id TEXT PRIMARY KEY,
    account_id TEXT NOT NULL,
    title TEXT NOT NULL,
    target_amount REAL NOT NULL,
    current_amount REAL NOT NULL DEFAULT 0.0,
    target_date TEXT NOT NULL,
    category TEXT DEFAULT 'General',
    status TEXT DEFAULT 'active',
    FOREIGN KEY(account_id) REFERENCES accounts(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS family_approvals (
    id TEXT PRIMARY KEY,
    teen_account_id TEXT NOT NULL,
    parent_account_id TEXT NOT NULL,
    amount REAL NOT NULL,
    description TEXT NOT NULL,
    category TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending', -- 'pending', 'approved', 'rejected'
    requested_at TEXT NOT NULL,
    reviewed_at TEXT,
    parent_notes TEXT DEFAULT '',
    FOREIGN KEY(teen_account_id) REFERENCES accounts(id) ON DELETE CASCADE,
    FOREIGN KEY(parent_account_id) REFERENCES accounts(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS business_invoices (
    id TEXT PRIMARY KEY,
    account_id TEXT NOT NULL,
    invoice_number TEXT NOT NULL,
    client_name TEXT NOT NULL,
    amount REAL NOT NULL,
    due_date TEXT NOT NULL,
    issue_date TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending', -- 'paid', 'pending', 'overdue'
    type TEXT NOT NULL DEFAULT 'receivable', -- 'receivable', 'payable'
    description TEXT DEFAULT '',
    FOREIGN KEY(account_id) REFERENCES accounts(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS business_inventory (
    id TEXT PRIMARY KEY,
    account_id TEXT NOT NULL,
    item_name TEXT NOT NULL,
    category TEXT NOT NULL,
    quantity INTEGER NOT NULL DEFAULT 0,
    unit_cost REAL NOT NULL DEFAULT 0.0,
    reorder_level INTEGER NOT NULL DEFAULT 10,
    last_restocked TEXT NOT NULL,
    FOREIGN KEY(account_id) REFERENCES accounts(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS ai_alerts (
    id TEXT PRIMARY KEY,
    account_id TEXT NOT NULL,
    alert_type TEXT NOT NULL, -- 'duplicate', 'suspicious_activity', 'budget_overrun', 'cash_flow_warning', 'saving_tip'
    severity TEXT NOT NULL DEFAULT 'medium', -- 'low', 'medium', 'high', 'critical'
    title TEXT NOT NULL,
    message TEXT NOT NULL,
    related_id TEXT DEFAULT '',
    created_at TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'active', -- 'active', 'dismissed', 'resolved'
    FOREIGN KEY(account_id) REFERENCES accounts(id) ON DELETE CASCADE
);

-- Performance indices for fast queries
CREATE INDEX IF NOT EXISTS idx_trans_account_date ON transactions(account_id, date);
CREATE INDEX IF NOT EXISTS idx_trans_category ON transactions(category);
CREATE INDEX IF NOT EXISTS idx_budgets_account_month ON budgets(account_id, month_year);
CREATE INDEX IF NOT EXISTS idx_invoices_account_status ON business_invoices(account_id, status);
CREATE INDEX IF NOT EXISTS idx_alerts_account_status ON ai_alerts(account_id, status);
"""

def get_db_path() -> str:
    os.makedirs(DB_DIR, exist_ok=True)
    return DB_PATH

@contextmanager
def get_db_connection() -> Generator[sqlite3.Connection, None, None]:
    """Context manager for SQLite connections with row_factory enabled."""
    conn = sqlite3.connect(get_db_path())
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

def init_db(force_recreate: bool = False) -> None:
    """Initialize SQLite tables and run seed data if empty."""
    os.makedirs(DB_DIR, exist_ok=True)
    if force_recreate and os.path.exists(DB_PATH):
        try:
            os.remove(DB_PATH)
        except Exception:
            pass

    with get_db_connection() as conn:
        conn.executescript(SCHEMA_SQL)
        
        # Check if accounts table is empty, if so, populate seed data
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM accounts")
        count = cursor.fetchone()[0]
        if count == 0:
            from finsphere.database.seed_data import populate_seed_data
            populate_seed_data(conn)

def execute_query(query: str, params: tuple = ()) -> List[Dict[str, Any]]:
    """Execute a read query and return list of dictionaries."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(query, params)
        rows = cursor.fetchall()
        return [dict(row) for row in rows]

def execute_insert(query: str, params: tuple = ()) -> None:
    """Execute write query (INSERT, UPDATE, DELETE)."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(query, params)
