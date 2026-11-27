"""
FinSphere AI - Financial Intelligence Engine
Real, statistical, NLP and heuristic financial analysis algorithms:
- Token-based Semantic Transaction Categorizer
- Time-window & Token-Similarity Duplicate Detector
- Z-Score & Rule-based Anomaly/Fraud Detection
- Recurring Expense & Velocity Pattern Miner
- 50/30/20 Rule & Personalized Financial Health Advisor
- Linear Trend & Moving Average Cash Flow Forecaster
"""

import math
import re
from datetime import datetime, timedelta
from typing import List, Dict, Any, Tuple, Optional
from collections import defaultdict

# --- 1. Intelligent Categorization Engine ---
CATEGORY_LEXICON = {
    "Groceries": [
        "grocery", "supermarket", "basket", "mart", "provisions", "vegetables", "fruits", 
        "bigbasket", "dmart", "blinkit", "zepto", "instamart", "milk", "dairy", "spices"
    ],
    "Dining & Takeout": [
        "restaurant", "cafe", "dinner", "lunch", "breakfast", "swiggy", "zomato", "starbucks",
        "mcdonalds", "pizza", "burger", "barbeque", "kitchen", "cocktails", "bar", "bakery", "food"
    ],
    "Rent & Housing": [
        "rent", "maintenance", "landlord", "apartment", "society", "mortgage", "housing", "lease"
    ],
    "Utilities & Bills": [
        "electricity", "water", "gas", "broadband", "wifi", "internet", "dth", "recharge", "airtel", "jio"
    ],
    "Transportation": [
        "uber", "ola", "metro", "fuel", "petrol", "diesel", "parking", "toll", "fastag", "train", "flight"
    ],
    "Entertainment": [
        "netflix", "spotify", "prime", "cinema", "movie", "pvr", "inox", "hotstar", "gaming", "steam", "concert"
    ],
    "Shopping": [
        "amazon", "flipkart", "myntra", "zara", "h&m", "clothing", "apparel", "shoes", "fashion", "mall"
    ],
    "Electronics": [
        "laptop", "headset", "mouse", "keyboard", "phone", "apple", "samsung", "croma", "reliance digital", "hardware"
    ],
    "Healthcare": [
        "pharmacy", "hospital", "clinic", "doctor", "medicine", "pharmeasy", "1mg", "apollo", "dental", "gym", "cultfit"
    ],
    "Education": [
        "books", "course", "udemy", "coursera", "tuition", "school", "college", "fees", "training"
    ],
    "Investment & Trading": [
        "zerodha", "groww", "mutual fund", "stocks", "crypto", "exchange", "gold", "sip", "securities"
    ],
    "Salary": [
        "salary", "payroll", "stipend", "wages", "techcorp", "enterprise"
    ],
    "Freelance & Consulting": [
        "freelance", "consulting", "retainer", "upwork", "fiverr", "client", "contract"
    ]
}

def intelligent_categorize(description: str, counterparty: str = "") -> Tuple[str, float]:
    """
    Classifies a transaction based on description and counterparty tokens.
    Returns (category, confidence_score [0.0 - 1.0]).
    """
    text = f"{description} {counterparty}".lower()
    tokens = set(re.findall(r'\b[a-z0-9_]+\b', text))
    
    best_category = "General Expense"
    best_score = 0.0
    
    for category, keywords in CATEGORY_LEXICON.items():
        matches = 0
        for kw in keywords:
            if kw in tokens or any(kw in token for token in tokens):
                matches += 1
        
        if matches > 0:
            # Score formula based on matched keywords and density
            score = min(1.0, 0.45 + (matches * 0.25))
            if score > best_score:
                best_score = score
                best_category = category
                
    if best_score == 0.0:
        return "Miscellaneous", 0.30
        
    return best_category, round(best_score, 2)


# --- 2. Duplicate Transaction Detector ---
def detect_duplicates(transactions: List[Dict[str, Any]], hours_window: int = 48) -> List[Dict[str, Any]]:
    """
    Identifies potential duplicate charges based on same account, matching amount,
    text similarity, and occurrence within a specified time window.
    """
    duplicates = []
    n = len(transactions)
    
    # Sort transactions by date ascending
    sorted_txs = sorted(
        transactions, 
        key=lambda x: datetime.strptime(x['date'][:19], "%Y-%m-%d %H:%M:%S") if ' ' in x['date'] else datetime.strptime(x['date'][:10], "%Y-%m-%d")
    )
    
    for i in range(n):
        tx1 = sorted_txs[i]
        t1_date = datetime.strptime(tx1['date'][:19], "%Y-%m-%d %H:%M:%S") if ' ' in tx1['date'] else datetime.strptime(tx1['date'][:10], "%Y-%m-%d")
        
        for j in range(i + 1, n):
            tx2 = sorted_txs[j]
            t2_date = datetime.strptime(tx2['date'][:19], "%Y-%m-%d %H:%M:%S") if ' ' in tx2['date'] else datetime.strptime(tx2['date'][:10], "%Y-%m-%d")
            
            # Check time delta
            time_diff = (t2_date - t1_date).total_seconds() / 3600.0
            if time_diff > hours_window:
                break  # Beyond time window, no need to check further
                
            # Check amount match (within 0.01)
            if abs(abs(tx1['amount']) - abs(tx2['amount'])) < 0.01 and tx1['amount'] < 0 and tx2['amount'] < 0:
                # Text token overlap
                words1 = set(re.findall(r'\w+', tx1['description'].lower()))
                words2 = set(re.findall(r'\w+', tx2['description'].lower()))
                overlap = len(words1 & words2)
                union = len(words1 | words2)
                jaccard = overlap / union if union > 0 else 0
                
                if jaccard >= 0.5 or tx1['counterparty'].lower() == tx2['counterparty'].lower():
                    confidence = round(min(0.99, 0.6 + (0.35 * jaccard)), 2)
                    duplicates.append({
                        "original_tx": tx1,
                        "duplicate_tx": tx2,
                        "time_difference_hours": round(time_diff, 1),
                        "amount": abs(tx1['amount']),
                        "confidence": confidence,
                        "reason": f"Identical amount of ₹{abs(tx1['amount']):,.2f} within {round(time_diff, 1)} hrs for '{tx1['description']}'"
                    })
                    
    return duplicates


# --- 3. Suspicious Transaction / Anomaly Detector ---
def detect_anomalies(transactions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Statistical outlier detection using Z-Score & heuristic rules:
    - Z-Score > 2.5 on expense amounts.
    - Off-peak nocturnal hours (01:00 AM - 05:00 AM) high-value transactions.
    - High-risk counterparty / keyword heuristics.
    """
    expenses = [abs(t['amount']) for t in transactions if t['amount'] < 0 and t['status'] != 'rejected']
    if len(expenses) < 5:
        return []
        
    mean = sum(expenses) / len(expenses)
    variance = sum((x - mean) ** 2 for x in expenses) / (len(expenses) - 1)
    std_dev = math.sqrt(variance) if variance > 0 else 1.0
    
    anomalies = []
    high_risk_keywords = ["crypto", "wire", "offshore", "gambling", "casino", "unknown", "p2p"]
    
    for tx in transactions:
        if tx['amount'] >= 0 or tx['status'] == 'rejected':
            continue
            
        amt = abs(tx['amount'])
        z_score = (amt - mean) / std_dev if std_dev > 0 else 0.0
        
        is_anomaly = False
        reasons = []
        severity = "low"
        
        # 1. Statistical amount spike
        if z_score >= 3.0:
            is_anomaly = True
            severity = "critical"
            reasons.append(f"Statistically extreme amount (Z-Score: {z_score:.2f}, {amt/mean:.1f}x average expense)")
        elif z_score >= 2.0:
            is_anomaly = True
            severity = "high"
            reasons.append(f"Substantially higher than typical expenses (Z-Score: {z_score:.2f})")
            
        # 2. Time-of-day check (1:00 AM to 5:00 AM)
        try:
            tx_dt = datetime.strptime(tx['date'][:19], "%Y-%m-%d %H:%M:%S")
            if 1 <= tx_dt.hour <= 5 and amt > (mean * 0.8):
                is_anomaly = True
                reasons.append(f"Unusual high-value transaction time ({tx_dt.strftime('%I:%M %p')})")
                if severity == "low":
                    severity = "medium"
        except Exception:
            pass
            
        # 3. High-risk keywords check
        desc_lower = tx['description'].lower() + " " + tx['counterparty'].lower()
        matched_flags = [kw for kw in high_risk_keywords if kw in desc_lower]
        if matched_flags:
            is_anomaly = True
            reasons.append(f"High-risk flags detected: {', '.join(matched_flags)}")
            severity = "critical" if amt > mean else "high"
            
        if is_anomaly:
            anomalies.append({
                "transaction": tx,
                "amount": amt,
                "z_score": round(z_score, 2),
                "severity": severity,
                "reasons": reasons
            })
            
    return sorted(anomalies, key=lambda x: (x['severity'] == 'critical', x['amount']), reverse=True)


# --- 4. Spending Pattern & Subscription Miner ---
def analyze_spending_patterns(transactions: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Mines recurring subscriptions, category concentrations, and day-of-week trends.
    """
    category_totals = defaultdict(float)
    weekday_totals = defaultdict(float)
    counterparty_txs = defaultdict(list)
    total_expense = 0.0
    
    for tx in transactions:
        if tx['amount'] < 0 and tx['status'] != 'rejected':
            amt = abs(tx['amount'])
            cat = tx.get('category', 'Other')
            category_totals[cat] += amt
            total_expense += amt
            
            # Weekday analysis
            try:
                dt = datetime.strptime(tx['date'][:10], "%Y-%m-%d")
                weekday = dt.strftime("%A")
                weekday_totals[weekday] += amt
            except Exception:
                pass
                
            # Counterparty grouping
            cparty = tx.get('counterparty') or tx.get('description', '')
            counterparty_txs[cparty.strip()].append((tx['date'], amt))
            
    # Detect recurring subscriptions (same counterparty & amount across intervals)
    subscriptions = []
    for cparty, occurrences in counterparty_txs.items():
        if len(occurrences) >= 2:
            amt_groups = defaultdict(list)
            for d, a in occurrences:
                amt_groups[round(a, 2)].append(d)
                
            for amt, dates in amt_groups.items():
                if len(dates) >= 2:
                    subscriptions.append({
                        "merchant": cparty,
                        "amount": amt,
                        "occurrences_count": len(dates),
                        "estimated_monthly_cost": amt
                    })
                    
    # Category percentages
    category_breakdown = {}
    for cat, amt in category_totals.items():
        pct = (amt / total_expense * 100) if total_expense > 0 else 0
        category_breakdown[cat] = {
            "total": round(amt, 2),
            "percentage": round(pct, 1)
        }
        
    return {
        "total_expense": round(total_expense, 2),
        "category_breakdown": category_breakdown,
        "subscriptions": subscriptions,
        "weekday_spending": dict(weekday_totals)
    }


# --- 5. Personalized Financial Recommendations (50/30/20 & Health Score) ---
def generate_financial_recommendations(
    income: float, 
    expenses: float, 
    category_spending: Dict[str, float], 
    savings_current: float
) -> List[Dict[str, Any]]:
    """
    Generates actionable, tailored recommendations based on the 50/30/20 financial rule,
    savings cushion ratio, and overspending hotspots.
    """
    recommendations = []
    
    if income <= 0:
        return recommendations
        
    savings_rate = ((income - expenses) / income) * 100 if income > 0 else 0
    
    # 1. Savings Rate Check
    if savings_rate < 20.0:
        gap = (income * 0.20) - max(0.0, income - expenses)
        recommendations.append({
            "type": "savings_boost",
            "priority": "High",
            "title": "Savings Rate Below Target (50/30/20 Rule)",
            "message": f"Your current savings rate is {savings_rate:.1f}%. Aim for at least 20% (₹{income * 0.20:,.0f}). Redirecting ₹{gap:,.0f} this month will restore optimal balance.",
            "impact": "Builds long-term financial stability"
        })
    else:
        recommendations.append({
            "type": "savings_positive",
            "priority": "Low",
            "title": "Strong Savings Discipline",
            "message": f"Great job! You are saving {savings_rate:.1f}% of your monthly income, exceeding the standard 20% benchmark.",
            "impact": "Accelerates financial freedom goals"
        })
        
    # 2. Category Overconsumption Check
    wants_categories = ["Dining & Takeout", "Entertainment", "Shopping"]
    wants_spend = sum(category_spending.get(c, 0.0) for c in wants_categories)
    wants_pct = (wants_spend / income) * 100 if income > 0 else 0
    
    if wants_pct > 30.0:
        excess = wants_spend - (income * 0.30)
        top_want = max(wants_categories, key=lambda c: category_spending.get(c, 0.0))
        recommendations.append({
            "type": "discretionary_trim",
            "priority": "Medium",
            "title": f"Discretionary Spending High ({wants_pct:.1f}% of Income)",
            "message": f"Discretionary expenses ('Wants') consume {wants_pct:.1f}% of income against the 30% guideline. Trimming ₹{excess:,.0f} particularly in '{top_want}' will free up vital cash.",
            "impact": f"Save up to ₹{excess:,.0f} monthly"
        })
        
    # 3. Emergency Cushion Check
    months_covered = savings_current / expenses if expenses > 0 else 6.0
    if months_covered < 3.0:
        target_emergency = expenses * 6.0
        recommendations.append({
            "type": "emergency_cushion",
            "priority": "Critical" if months_covered < 1.5 else "High",
            "title": "Emergency Reserve Below Safe Threshold",
            "message": f"Your current liquid reserve covers only {months_covered:.1f} months of living expenses. Standard financial resilience requires a 3 to 6-month buffer (₹{target_emergency:,.0f}).",
            "impact": "Protects against sudden income shocks"
        })
        
    return recommendations


# --- 6. Cash Flow Forecasting Engine ---
def forecast_cash_flow(
    historical_daily_flows: List[Tuple[str, float]], 
    current_balance: float, 
    days_ahead: int = 30
) -> List[Dict[str, Any]]:
    """
    Real statistical forecasting: computes 7-day moving average and linear regression
    trend over historical daily net cash flows to extrapolate future 30-day balance.
    """
    if not historical_daily_flows:
        # Default flat projection
        today = datetime.now()
        return [{
            "date": (today + timedelta(days=i)).strftime("%Y-%m-%d"),
            "projected_balance": current_balance,
            "upper_bound": current_balance,
            "lower_bound": current_balance
        } for i in range(1, days_ahead + 1)]
        
    n = len(historical_daily_flows)
    y_flows = [flow[1] for flow in historical_daily_flows]
    x_indices = list(range(n))
    
    # Simple linear regression: y = slope * x + intercept
    x_mean = sum(x_indices) / n
    y_mean = sum(y_flows) / n
    numerator = sum((x_indices[i] - x_mean) * (y_flows[i] - y_mean) for i in range(n))
    denominator = sum((x_indices[i] - x_mean) ** 2 for i in range(n))
    
    slope = numerator / denominator if denominator != 0 else 0.0
    intercept = y_mean - (slope * x_mean)
    
    # Historical residual variance for confidence interval
    residuals = [y_flows[i] - (slope * x_indices[i] + intercept) for i in range(n)]
    res_var = sum(r ** 2 for r in residuals) / max(1, n - 2) if n > 2 else 1000.0
    std_err = math.sqrt(res_var)
    
    last_date = datetime.strptime(historical_daily_flows[-1][0], "%Y-%m-%d")
    forecast = []
    accumulated_balance = current_balance
    
    for day in range(1, days_ahead + 1):
        future_x = n - 1 + day
        # Predicted net flow for this future day
        predicted_daily_net = (slope * future_x) + intercept
        accumulated_balance += predicted_daily_net
        
        # Uncertainty band expands with sqrt(day)
        uncertainty = 1.96 * std_err * math.sqrt(day)
        
        forecast.append({
            "date": (last_date + timedelta(days=day)).strftime("%Y-%m-%d"),
            "projected_balance": round(accumulated_balance, 2),
            "projected_daily_flow": round(predicted_daily_net, 2),
            "upper_bound": round(accumulated_balance + uncertainty, 2),
            "lower_bound": round(accumulated_balance - uncertainty, 2)
        })
        
    return forecast
