# FinSphere AI — Intelligent Financial Management Ecosystem

**Problem Statement Code:** `PS-FIN-01`  
**Built with:** Python, Streamlit, SQLite (WAL mode), Plotly, NLP/Statistical AI

---

## 🌟 Executive Summary

**FinSphere AI** is an intelligent, multi-persona financial management ecosystem developed for the **PS-FIN-01** hackathon challenge. It seamlessly bridges **Personal Finance**, **Family Governance**, and **Small Business Treasury** into a single reactive cockpit powered by mathematically grounded financial intelligence algorithms (no hardcoded or fake AI claims).

---

## 🎬 Walkthrough Demo & Screenshots

![FinSphere AI Walkthrough Demo](docs/demo/finsphere_demo.gif)

> 📹 **Video Walkthrough (MP4)**: [`docs/demo/finsphere_demo_walkthrough.mp4`](docs/demo/finsphere_demo_walkthrough.mp4)

| Module | High-Resolution Preview |
| :--- | :--- |
| **01. Executive Command Center** | ![Executive Dashboard](docs/screenshots/01_executive_dashboard.png) |
| **02. Personal Finance & Budgets** | ![Personal Finance](docs/screenshots/02_personal_finance.png) |
| **03. Family Governance & Approvals** | ![Family Finance](docs/screenshots/03_family_finance.png) |
| **04. Small Business & Cash Flow** | ![Small Business](docs/screenshots/04_business_cashflow.png) |
| **05. AI Financial Intelligence** | ![AI Intelligence](docs/screenshots/05_ai_intelligence.png) |

---

## 🏛️ Ecosystem Architecture & Core Modules

### 1. 💳 Personal Finance
- **Transaction Ledger**: Add and track income and expenses across UPI, Card, NetBanking, and Cash.
- **Intelligent Auto-Categorization**: Natural Language keyword tokenization classifies transactions across 14 fintech categories with confidence scoring.
- **Monthly Budget Engine**: Set category spending caps, monitor real-time spent vs. remaining amounts, and trigger visual overrun warnings.
- **Savings Goals Vault**: Goal creation with target dates and interactive one-click deposits deducting from liquid savings.
- **Deep-Dive Spending Analytics**: Category distribution donut charts, spending velocity, and payment method breakdowns.

### 2. 👨‍👩‍👧 Family Finance & Allowance Governance
- **Multi-Role Accounts**: Distinct Parent (`ACC-PARENT-01`) and Teenager (`ACC-TEEN-01`) ledgers.
- **Allowance Manager**: Automated monthly allowance tracking and 1-click allowance disbursal from Parent to Teen.
- **Spending Guardrails**: Configurable per-transaction spending limits (e.g. ₹1,500).
- **Approval Workflow & Gatekeeper**: 
  - Purchases $\le$ limit: auto-approved instantly.
  - Purchases $>$ limit: flagged and routed to the **Parent Approval Queue**.
- **Parent Action Center**: Parents can approve or reject with custom review notes; approvals automatically settle balances.

### 3. 🏢 Small Business Finance & Cash-Flow Engine
- **Sales & Revenue Tracking**: Log client milestone payments, retainers, and SaaS revenue.
- **Inventory Expenses & SKU Valuation**: Real-time stock levels, unit economics, total asset valuation, and automated **Low-Stock Reorder Triggers**.
- **Pending Payments Management**: 
  - **Accounts Receivable**: Incoming client invoices with aging and overdue badges.
  - **Accounts Payable**: Outgoing vendor bills.
  - **1-Click Settlement**: Deposit receivable or pay bills directly updating ledger balance.
- **Cash-Flow Monitoring**: Daily net inflows vs outflows.
- **Cash-Flow Forecasting**: Real statistical forecasting using linear trend regression and moving averages over historical cash flow, producing a 30-day projected balance with 95% confidence intervals.

### 4. 🤖 AI Financial Intelligence Engine (No Fake AI)
- **Token-Based Semantic Categorizer**: Real-time NLP classifier matching transaction tokens against structured lexical ontologies.
- **Duplicate Charge Detector**: Flags double billings matching counterparty, identical amounts, and occurrence within 48 hours.
- **Statistical Outlier & Anomaly Detection**: Calculates Z-Score ($Z = \frac{x - \mu}{\sigma}$) against expense history ($|Z| > 2.0$), flags nocturnal charges (1:00 AM – 5:00 AM), and monitors high-risk keywords.
- **50/30/20 Financial Health Diagnosis**: Compares actual living costs against Needs (50%), Wants (30%), and Savings (20%).
- **Recurring Subscription Miner**: Discovers automated periodic subscription streams (Netflix, AWS, Broadband).
- **Personalized Financial Advisory**: Generates actionable, data-driven savings recommendations.

### 5. 🌐 Command Dashboard
- Modern dark fintech glassmorphism design.
- Multi-portfolio net worth consolidation across 4 accounts.
- Inflow, outflow, and net capital metrics.
- Interactive Plotly cash flow waterfall and category donut charts.
- Live AI alerts carousel.
- Consolidated transaction ledger.

---

## 🚀 How to Run Locally

### Prerequisites
- Python 3.10+ installed.

### Option 1: PowerShell Script
```powershell
.\start_finsphere.ps1
```

### Option 2: Python Runner
```bash
python run_finsphere.py
```

### Option 3: Direct Streamlit CLI
```bash
python -m streamlit run finsphere/app.py
```

---

## 🧪 Testing Backend Integrity
A test suite is included to verify all financial algorithms, databases, and approval workflows:
```bash
python test_backend.py
```
Outputs:
```text
==> Initializing test database...
==> Testing AI Categorization...
    [PASS] AI Categorization accurately classifies various inputs.
==> Testing AI Duplicate & Anomaly Engine...
    [PASS] Duplicate detection flagged 1 duplicate(s)
    [PASS] Anomaly detection flagged 1 outlier(s) with Z-Scores up to 2.98.
==> Testing Recommendations & Patterns...
    [PASS] Generated 2 data-backed financial recommendations.
==> Testing Family Finance Workflow...
    [PASS] Family spending limit gatekeeper & parent approval lifecycle verified.
==> Testing Small Business Finance & Forecast...
    [PASS] Small business cash flow, inventory (5 items), and 30-day forecast verified.
```
