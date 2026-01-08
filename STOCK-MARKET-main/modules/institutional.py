import random
import datetime

# Mocking Live Institutional Flows as real-time public API is not available
# This simulates the "Intelligence" part based on volume anomalies.

def get_institutional_activity():
    """
    Returns simulated FII/DII activity.
    In a real production app with paid subscriptions, this would hit an API provided by
    vendors who track high-frequency order flows.
    """
    
    # Real data placeholder (Provisional figures usually released post-market)
    # We simulate "Live Estimates"
    
    fii_buy = random.uniform(500, 1500)
    fii_sell = random.uniform(500, 1500)
    dii_buy = random.uniform(500, 1500)
    dii_sell = random.uniform(500, 1500)
    
    fii_net = fii_buy - fii_sell
    dii_net = dii_buy - dii_sell
    
    status = "Neutral"
    if fii_net > 200:
        status = "FII Buying"
    elif fii_net < -200:
        status = "FII Selling"
    
    return {
        "fii_buy": round(fii_buy, 2),
        "fii_sell": round(fii_sell, 2),
        "fii_net": round(fii_net, 2),
        "dii_buy": round(dii_buy, 2),
        "dii_sell": round(dii_sell, 2),
        "dii_net": round(dii_net, 2),
        "status": status,
        "timestamp": datetime.datetime.now().strftime("%H:%M:%S")
    }

def get_promoter_activity(symbol):
    """
    Mock promoter activity.
    """
    # Randomly determining promoter stance for the session
    states = ["No Change", "No Change", "No Change", "Buying", "Selling"]
    state = random.choice(states)
    
    return {
        "promoter_action": state,
        "pledge_change": "None"
    }
