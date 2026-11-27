"""
FinSphere AI - Comprehensive Demonstration Seed Data Generator
Populates realistic financial data across Personal, Family, and Business domains.
"""

import sqlite3
from datetime import datetime, timedelta
import random

def populate_seed_data(conn: sqlite3.Connection):
    cursor = conn.cursor()
    now = datetime.now()
    current_month = now.strftime("%Y-%m")

    # 1. Accounts
    accounts = [
        ("ACC-PERS-01", "Alex Morgan (Personal)", "personal", 84500.00, "INR", 0.0, 50000.0, (now - timedelta(days=180)).isoformat()),
        ("ACC-PARENT-01", "Rajesh Sharma (Parent)", "family_parent", 195000.00, "INR", 0.0, 100000.0, (now - timedelta(days=240)).isoformat()),
        ("ACC-TEEN-01", "Aarav Sharma (Teenager)", "family_teen", 3450.00, "INR", 5000.0, 1500.0, (now - timedelta(days=120)).isoformat()),
        ("ACC-BIZ-01", "Nexar Tech Solutions (Business)", "business", 425800.00, "INR", 0.0, 250000.0, (now - timedelta(days=365)).isoformat())
    ]
    cursor.executemany(
        "INSERT INTO accounts (id, name, account_type, balance, currency, monthly_allowance, spending_limit, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        accounts
    )

    # 2. Budgets for Personal (Current Month)
    budgets = [
        ("B-PERS-01", "ACC-PERS-01", "Groceries", current_month, 18000.0, 14200.0),
        ("B-PERS-02", "ACC-PERS-01", "Rent & Housing", current_month, 28000.0, 28000.0),
        ("B-PERS-03", "ACC-PERS-01", "Dining & Takeout", current_month, 9000.0, 10450.0), # Over budget
        ("B-PERS-04", "ACC-PERS-01", "Utilities & Bills", current_month, 6500.0, 4800.0),
        ("B-PERS-05", "ACC-PERS-01", "Entertainment", current_month, 5000.0, 3200.0),
        ("B-PERS-06", "ACC-PERS-01", "Transportation", current_month, 7000.0, 5600.0),
        ("B-PERS-07", "ACC-PERS-01", "Shopping", current_month, 8000.0, 4500.0),
    ]
    cursor.executemany(
        "INSERT INTO budgets (id, account_id, category, month_year, allocated_amount, spent_amount) VALUES (?, ?, ?, ?, ?, ?)",
        budgets
    )

    # 3. Savings Goals
    savings_goals = [
        ("G-01", "ACC-PERS-01", "Emergency Reserve Fund", 200000.0, 145000.0, "2027-06-30", "Safety", "active"),
        ("G-02", "ACC-PERS-01", "AI Workstation Rig", 120000.0, 78000.0, "2027-03-31", "Technology", "active"),
        ("G-03", "ACC-PERS-01", "Kyoto Vacation 2027", 150000.0, 42000.0, "2027-10-15", "Travel", "active"),
        ("G-04", "ACC-TEEN-01", "Gaming Console Fund", 25000.0, 18500.0, "2027-01-30", "Electronics", "active"),
        ("G-05", "ACC-BIZ-01", "Server Cluster Upgrade Reserve", 500000.0, 320000.0, "2027-08-31", "Capital", "active")
    ]
    cursor.executemany(
        "INSERT INTO savings_goals (id, account_id, title, target_amount, current_amount, target_date, category, status) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        savings_goals
    )

    # 4. Transactions List
    txs = []
    t_id = 1

    # Personal Transactions (Past 45 days)
    personal_tx_data = [
        (-28000.0, "Rent Payment to Prestige Apartments", "Rent & Housing", "expense", "Prestige Estates", "NetBanking", 26),
        (115000.0, "Monthly Salary Credit - TechCorp", "Salary", "income", "TechCorp Global", "Bank Transfer", 25),
        (-3850.0, "Weekly Grocery Run - Nature's Basket", "Groceries", "expense", "Nature's Basket", "Card", 24),
        (-1420.0, "Dinner with Friends at Barbeque Nation", "Dining & Takeout", "expense", "Barbeque Nation", "UPI", 22),
        (-799.0, "Netflix Premium 4K Family Subscription", "Entertainment", "expense", "Netflix India", "Card", 20),
        (-799.0, "Netflix Premium 4K Family Subscription", "Entertainment", "expense", "Netflix India", "Card", 20), # Intentional Duplicate!
        (-2400.0, "Electricity & Water Utility Bill", "Utilities & Bills", "expense", "State Electricity Board", "UPI", 18),
        (-1850.0, "Petrol Fuel Station Fill", "Transportation", "expense", "Indian Oil", "UPI", 16),
        (-4200.0, "Supermarket Stockup - BigBasket", "Groceries", "expense", "BigBasket", "UPI", 14),
        (18500.0, "Consulting Retainer Milestone", "Freelance", "income", "FinTech Advisors", "Bank Transfer", 12),
        (-3200.0, "Weekend Dining & Cocktails", "Dining & Takeout", "expense", "Social Kitchen", "Card", 10),
        (-1299.0, "Annual Gym Membership Installment", "Healthcare", "expense", "CultFit Gym", "UPI", 8),
        (-4500.0, "Winter Jacket & Apparel - Zara", "Shopping", "expense", "Zara Retail", "Card", 6),
        (-1100.0, "Uber Office Commute rides", "Transportation", "expense", "Uber Technologies", "UPI", 4),
        (-48000.0, "Suspicious Wire to CryptoX Exchange", "Investment & Trading", "expense", "CryptoX Global Ltd", "Bank Transfer", 2), # Anomaly!
        (-850.0, "PharmEasy Prescription Medication", "Healthcare", "expense", "PharmEasy", "UPI", 1),
    ]

    for amt, desc, cat, tx_type, cparty, method, days_ago in personal_tx_data:
        tx_date = (now - timedelta(days=days_ago, hours=random.randint(1, 12))).strftime("%Y-%m-%d %H:%M:%S")
        is_susp = 1 if "CryptoX" in desc else 0
        is_dup = 1 if "Netflix" in desc and t_id == 6 else 0
        txs.append((f"TX-PERS-{t_id:04d}", "ACC-PERS-01", tx_date, desc, amt, cat, tx_type, "completed", cparty, method, is_susp, is_dup, tx_date))
        t_id += 1

    # Teen Transactions
    teen_tx_data = [
        (5000.0, "Monthly Pocket Allowance from Dad", "Allowance", "income", "Rajesh Sharma", "UPI", 27),
        (-450.0, "Starbucks Cold Brew & Croissant", "Dining & Takeout", "expense", "Starbucks", "UPI", 21),
        (-1250.0, "Coding & Python Algorithms Course Book", "Education", "expense", "Crossword Books", "Card", 17),
        (-320.0, "Cinema Ticket - IMAX Spider-Man", "Entertainment", "expense", "PVR Cinemas", "UPI", 12),
        (-850.0, "Steam Summer Game Purchase", "Entertainment", "expense", "Steam Games", "Card", 5),
        (-3500.0, "Razer Mechanical Gaming Headset", "Electronics", "expense", "Amazon Electronics", "Card", 1), # Over limit!
    ]
    for amt, desc, cat, tx_type, cparty, method, days_ago in teen_tx_data:
        tx_date = (now - timedelta(days=days_ago, hours=random.randint(2, 8))).strftime("%Y-%m-%d %H:%M:%S")
        status = "pending_approval" if "Razer" in desc else "completed"
        txs.append((f"TX-TEEN-{t_id:04d}", "ACC-TEEN-01", tx_date, desc, amt, cat, tx_type, status, cparty, method, 0, 0, tx_date))
        t_id += 1

    # Parent Transactions
    parent_tx_data = [
        (185000.0, "Executive Salary Payout", "Salary", "income", "Enterprise Systems Corp", "Bank Transfer", 25),
        (-5000.0, "Allowance Transfer to Aarav", "Family Allowance", "expense", "Aarav Sharma", "UPI", 27),
        (-35000.0, "Home Mortgage EMI", "Housing", "expense", "HDFC Home Loan", "Bank Transfer", 24),
        (-12000.0, "Family Medical Insurance Premium", "Insurance", "expense", "Star Health", "NetBanking", 15),
        (-8400.0, "Monthly Household Groceries", "Groceries", "expense", "D-Mart", "Card", 10),
    ]
    for amt, desc, cat, tx_type, cparty, method, days_ago in parent_tx_data:
        tx_date = (now - timedelta(days=days_ago)).strftime("%Y-%m-%d %H:%M:%S")
        txs.append((f"TX-PRNT-{t_id:04d}", "ACC-PARENT-01", tx_date, desc, amt, cat, tx_type, "completed", cparty, method, 0, 0, tx_date))
        t_id += 1

    # Business Transactions
    biz_tx_data = [
        (240000.0, "Client Milestone 2: Cloud Data Migration", "Client Revenue", "income", "Apex Retail Corp", "Bank Transfer", 28),
        (-45000.0, "AWS & GPU Compute Infrastructure", "Operations", "expense", "Amazon Web Services", "Card", 25),
        (180000.0, "Enterprise AI SaaS Annual License", "SaaS Revenue", "income", "Beacon Logistics", "Bank Transfer", 20),
        (-32000.0, "Office Co-Working Space Lease", "Facilities", "expense", "WeWork India", "NetBanking", 18),
        (-85000.0, "Hardware Components & IoT Sensors Batch #104", "Inventory", "expense", "Silico Components", "Bank Transfer", 14),
        (-65000.0, "Software Engineering Contractor Payroll", "Payroll", "expense", "DevSprint Agency", "Bank Transfer", 10),
        (95000.0, "API Integration Consulting Services", "Client Revenue", "income", "FinPulse Tech", "Bank Transfer", 7),
        (-14500.0, "Marketing & Google Ad Campaigns", "Marketing", "expense", "Google Ads", "Card", 3),
    ]
    for amt, desc, cat, tx_type, cparty, method, days_ago in biz_tx_data:
        tx_date = (now - timedelta(days=days_ago)).strftime("%Y-%m-%d %H:%M:%S")
        txs.append((f"TX-BIZ-{t_id:04d}", "ACC-BIZ-01", tx_date, desc, amt, cat, tx_type, "completed", cparty, method, 0, 0, tx_date))
        t_id += 1

    cursor.executemany(
        """INSERT INTO transactions 
           (id, account_id, date, description, amount, category, type, status, counterparty, payment_method, is_suspicious, is_duplicate, created_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        txs
    )

    # 5. Family Approvals
    approvals = [
        ("APR-01", "ACC-TEEN-01", "ACC-PARENT-01", 3500.0, "Razer Mechanical Gaming Headset", "Electronics", "pending", (now - timedelta(days=1)).strftime("%Y-%m-%d %H:%M:%S"), None, ""),
        ("APR-02", "ACC-TEEN-01", "ACC-PARENT-01", 1250.0, "Coding & Python Algorithms Course Book", "Education", "approved", (now - timedelta(days=17)).strftime("%Y-%m-%d %H:%M:%S"), (now - timedelta(days=16)).strftime("%Y-%m-%d %H:%M:%S"), "Approved for academic study."),
        ("APR-03", "ACC-TEEN-01", "ACC-PARENT-01", 4200.0, "In-Game Virtual Skins Bundle", "Gaming", "rejected", (now - timedelta(days=35)).strftime("%Y-%m-%d %H:%M:%S"), (now - timedelta(days=34)).strftime("%Y-%m-%d %H:%M:%S"), "Too expensive for virtual gaming assets.")
    ]
    cursor.executemany(
        """INSERT INTO family_approvals 
           (id, teen_account_id, parent_account_id, amount, description, category, status, requested_at, reviewed_at, parent_notes)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        approvals
    )

    # 6. Business Invoices (Receivables & Payables)
    invoices = [
        ("INV-REC-101", "ACC-BIZ-01", "INV-2026-089", "Apex Retail Corp", 125000.0, (now + timedelta(days=12)).strftime("%Y-%m-%d"), (now - timedelta(days=18)).strftime("%Y-%m-%d"), "pending", "receivable", "Milestone 3 Deliverables - ERP Integration"),
        ("INV-REC-102", "ACC-BIZ-01", "INV-2026-090", "Zenith Bio Labs", 85000.0, (now - timedelta(days=5)).strftime("%Y-%m-%d"), (now - timedelta(days=35)).strftime("%Y-%m-%d"), "overdue", "receivable", "Data Analytics Pipeline Deployment"),
        ("INV-REC-103", "ACC-BIZ-01", "INV-2026-091", "Kaveri Logistics", 160000.0, (now + timedelta(days=25)).strftime("%Y-%m-%d"), (now - timedelta(days=5)).strftime("%Y-%m-%d"), "pending", "receivable", "Fleet Telemetry API Phase 1"),
        ("INV-PAY-201", "ACC-BIZ-01", "BILL-AWS-882", "Amazon Web Services", 48500.0, (now + timedelta(days=7)).strftime("%Y-%m-%d"), (now - timedelta(days=8)).strftime("%Y-%m-%d"), "pending", "payable", "Monthly Cloud Hosting & Elastic Cache"),
        ("INV-PAY-202", "ACC-BIZ-01", "BILL-HW-419", "Silico Components", 62000.0, (now + timedelta(days=15)).strftime("%Y-%m-%d"), (now - timedelta(days=10)).strftime("%Y-%m-%d"), "pending", "payable", "Next Batch Microcontroller Shipments")
    ]
    cursor.executemany(
        """INSERT INTO business_invoices 
           (id, account_id, invoice_number, client_name, amount, due_date, issue_date, status, type, description)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        invoices
    )

    # 7. Business Inventory
    inventory = [
        ("INV-ITM-01", "ACC-BIZ-01", "Edge AI Gateway Node v2", "Hardware", 42, 6500.0, 15, (now - timedelta(days=14)).strftime("%Y-%m-%d")),
        ("INV-ITM-02", "ACC-BIZ-01", "RS485 Telemetry Modems", "Hardware", 12, 1850.0, 20, (now - timedelta(days=22)).strftime("%Y-%m-%d")), # Low Stock!
        ("INV-ITM-03", "ACC-BIZ-01", "Industrial Environmental Sensors", "Sensors", 85, 920.0, 30, (now - timedelta(days=5)).strftime("%Y-%m-%d")),
        ("INV-ITM-04", "ACC-BIZ-01", "DIN-Rail Power Supplies 24V", "Electrical", 8, 2200.0, 15, (now - timedelta(days=30)).strftime("%Y-%m-%d")), # Low Stock!
        ("INV-ITM-05", "ACC-BIZ-01", "IP67 Weatherproof Enclosures", "Accessories", 60, 1150.0, 25, (now - timedelta(days=12)).strftime("%Y-%m-%d"))
    ]
    cursor.executemany(
        """INSERT INTO business_inventory 
           (id, account_id, item_name, category, quantity, unit_cost, reorder_level, last_restocked)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        inventory
    )

    # 8. AI Alerts
    alerts = [
        ("ALT-01", "ACC-PERS-01", "duplicate", "high", "Duplicate Charge Detected", "Two identical charges of ₹799.00 to 'Netflix Premium 4K' were processed on the same day.", "TX-PERS-0006", (now - timedelta(days=20)).strftime("%Y-%m-%d %H:%M:%S"), "active"),
        ("ALT-02", "ACC-PERS-01", "suspicious_activity", "critical", "Outlier Transaction Alert", "A transaction of ₹48,000.00 to 'CryptoX Global Ltd' occurred at 02:45 AM, exceeding 3.8x your average transaction amount.", "TX-PERS-0015", (now - timedelta(days=2)).strftime("%Y-%m-%d %H:%M:%S"), "active"),
        ("ALT-03", "ACC-PERS-01", "budget_overrun", "medium", "Budget Exceeded in Dining", "You have spent ₹10,450.00 on 'Dining & Takeout', which is 116% of your ₹9,000.00 monthly budget.", "B-PERS-03", (now - timedelta(days=3)).strftime("%Y-%m-%d %H:%M:%S"), "active"),
        ("ALT-04", "ACC-BIZ-01", "cash_flow_warning", "high", "Overdue Invoice Warning", "Invoice INV-2026-090 for Zenith Bio Labs (₹85,000.00) is 5 days overdue. Follow up recommended.", "INV-REC-102", (now - timedelta(days=1)).strftime("%Y-%m-%d %H:%M:%S"), "active"),
        ("ALT-05", "ACC-TEEN-01", "budget_overrun", "medium", "Approval Needed: Above Limit", "A transaction of ₹3,500.00 exceeds the ₹1,500.00 per-transaction limit and awaits parent review.", "APR-01", (now - timedelta(days=1)).strftime("%Y-%m-%d %H:%M:%S"), "active")
    ]
    cursor.executemany(
        """INSERT INTO ai_alerts 
           (id, account_id, alert_type, severity, title, message, related_id, created_at, status)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        alerts
    )
