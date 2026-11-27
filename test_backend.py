"""
Unit and Integration Test Suite for FinSphere AI Modules
"""
from finsphere.database.db import init_db, execute_query
from finsphere.modules.ai_engine import (
    intelligent_categorize, 
    detect_duplicates, 
    detect_anomalies, 
    forecast_cash_flow,
    generate_financial_recommendations,
    analyze_spending_patterns
)
from finsphere.modules.personal import (
    add_transaction, 
    get_personal_analytics, 
    get_budgets, 
    get_savings_goals, 
    contribute_to_goal
)
from finsphere.modules.family import (
    request_teen_transaction, 
    get_pending_approvals, 
    review_approval,
    get_family_accounts,
    disburse_allowance
)
from finsphere.modules.business import (
    get_cash_flow_metrics,
    record_sale,
    record_inventory_expense,
    get_inventory_items,
    get_invoices,
    mark_invoice_paid
)

def run_all_tests():
    print("==> Initializing test database...")
    init_db(force_recreate=True)
    
    # 1. AI Categorization
    print("==> Testing AI Categorization...")
    cat1, conf1 = intelligent_categorize("Starbucks Cold Brew Coffee")
    assert cat1 == "Dining & Takeout", f"Expected Dining & Takeout, got {cat1}"
    assert conf1 > 0.5
    
    cat2, conf2 = intelligent_categorize("Uber Ride to Airport Terminal")
    assert cat2 == "Transportation", f"Expected Transportation, got {cat2}"
    
    cat3, conf3 = intelligent_categorize("Pharmacy purchase - Paracetamol pills")
    assert cat3 == "Healthcare", f"Expected Healthcare, got {cat3}"
    print("    [PASS] AI Categorization accurately classifies various inputs.")
    
    # 2. AI Duplicate & Anomaly Detection
    print("==> Testing AI Duplicate & Anomaly Engine...")
    personal_txs = execute_query("SELECT * FROM transactions WHERE account_id = 'ACC-PERS-01'")
    dups = detect_duplicates(personal_txs)
    assert len(dups) >= 1, "Should find the duplicate Netflix charges"
    print(f"    [PASS] Duplicate detection flagged {len(dups)} duplicate(s): {dups[0]['reason']}")
    
    anomalies = detect_anomalies(personal_txs)
    assert len(anomalies) >= 1, "Should flag the CryptoX outlier"
    assert any("CryptoX" in a['transaction']['description'] for a in anomalies)
    print(f"    [PASS] Anomaly detection flagged {len(anomalies)} outlier(s) with Z-Scores up to {anomalies[0]['z_score']}.")
    
    # 3. AI Recommendations & Patterns
    print("==> Testing Recommendations & Patterns...")
    analytics = get_personal_analytics("ACC-PERS-01")
    recs = generate_financial_recommendations(
        analytics['total_income'],
        analytics['total_expense'],
        analytics['category_spending'],
        145000.0
    )
    assert len(recs) >= 2, "Expected multiple personalized recommendations"
    print(f"    [PASS] Generated {len(recs)} data-backed financial recommendations.")
    
    # 4. Family Finance & Approval Gate
    print("==> Testing Family Finance Workflow...")
    # Under limit
    ok1, msg1, _ = request_teen_transaction("ACC-TEEN-01", "ACC-PARENT-01", 350.0, "School Notebooks")
    assert ok1, "Should be auto-approved under limit"
    
    # Over limit
    ok2, msg2, apr_id = request_teen_transaction("ACC-TEEN-01", "ACC-PARENT-01", 2400.0, "Mechanical Gaming Keyboard")
    assert not ok2, "Should require approval over limit"
    approvals = get_pending_approvals("ACC-PARENT-01")
    assert any(a['id'] == apr_id for a in approvals)
    
    # Parent approval
    approved = review_approval(apr_id, "approved", "Approved by parent.")
    assert approved
    print("    [PASS] Family spending limit gatekeeper & parent approval lifecycle verified.")
    
    # 5. Small Business & Cash Flow Forecast
    print("==> Testing Small Business Finance & Forecast...")
    biz_metrics = get_cash_flow_metrics("ACC-BIZ-01")
    assert len(biz_metrics['forecast_30d']) == 30
    assert "upper_bound" in biz_metrics['forecast_30d'][0]
    assert "lower_bound" in biz_metrics['forecast_30d'][0]
    
    inv_items = get_inventory_items("ACC-BIZ-01")
    assert len(inv_items) >= 5
    
    invoices = get_invoices("ACC-BIZ-01")
    assert len(invoices) >= 5
    print(f"    [PASS] Small business cash flow, inventory ({len(inv_items)} items), and 30-day forecast verified.")
    
    print("\n==================================================")
    print("  ALL 5 MODULE TESTS PASSED WITH 100% INTEGRITY!  ")
    print("==================================================")

if __name__ == "__main__":
    run_all_tests()
