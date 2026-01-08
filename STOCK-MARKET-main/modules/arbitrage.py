def calculate_signal(market_data, sentiment_score, institutional_data, promoter_data, news_investor_actions=None):
    """
    Calculates the detailed trading signal based on aggregated data links.
    
    Weights:
    - Sentiment: 30%
    - Institutional Flow (FII/DII): 30%
    - Technical (Price vs Day Avg): 20%
    - Fresh Investor Action (News/Promoter): 20%
    """
    if not market_data:
        return {"signal": "NEUTRAL", "confidence": 0, "reasons": ["No Market Data"]}
        
    score = 0
    reasons = []
    
    # 1. Sentiment Analysis (-1 to 1) -> Map to -30 to +30
    sent_impact = 30 * sentiment_score
    if sentiment_score > 0.4:
        reasons.append(f"Strong Positive Sentiment ({sentiment_score})")
    elif sentiment_score > 0.1:
        reasons.append(f"Mild Positive Sentiment ({sentiment_score})")
    elif sentiment_score < -0.4:
        reasons.append(f"Strong Negative Sentiment ({sentiment_score})")
    elif sentiment_score < -0.1:
        reasons.append(f"Mild Negative Sentiment ({sentiment_score})")
    score += sent_impact
    
    # 2. Institutional Activity (FII + DII)
    fii_net = institutional_data.get("fii_net", 0)
    dii_net = institutional_data.get("dii_net", 0)
    inst_impact = 0
    
    if fii_net > 500 and dii_net > 500:
        inst_impact = 30
        reasons.append("Consensus Institutional Buying (FII & DII)")
    elif fii_net > 500:
        inst_impact = 20
        reasons.append("Strong FII Buying Interest")
    elif fii_net < -500:
        inst_impact = -20
        reasons.append("Strong FII Selling Pressure")
    
    if dii_net > 500:
        inst_impact += 10
        reasons.append("Domestic Support (DII Buying)")
    
    score += inst_impact
    
    # 3. Technicals (Price vs Day Avg) - Value Logic
    ltp = market_data.get("ltp", 0)
    day_avg = market_data.get("day_avg", 0)
    
    if day_avg > 0:
        diff_pct = ((ltp - day_avg) / day_avg) * 100
        if diff_pct < -1:
            score += 20
            reasons.append("Price significantly below Day Avg (Value Zone)")
        elif diff_pct > 1:
            score -= 20
            reasons.append("Price significantly above Day Avg (Potential Overbought)")
            
    # 4. Fresh Investor Action (News Detection)
    fresh_action_score = 0
    if news_investor_actions:
        for action in news_investor_actions:
            if "Detected" in action:
                if "Increase" in action or "Block" in action or "Bulk" in action:
                    fresh_action_score += 15
                    reasons.append(f"FRESH ACTION: {action} (Bullish)")
                elif "Sale" in action:
                    fresh_action_score -= 15
                    reasons.append(f"FRESH ACTION: {action} (Bearish)")
    
    # Promoter Action Bonus
    promoter_action = promoter_data.get("promoter_action", "No Change")
    if promoter_action == "Buying":
        fresh_action_score += 10
        reasons.append("Promoter Buying Detected")
    elif promoter_action == "Selling":
        fresh_action_score -= 10
        reasons.append("Promoter Selling Detected")
        
    score += min(max(fresh_action_score, -20), 20) # Cap impact
    
    # Final Decision
    confidence = abs(score)
    if score >= 45:
        signal = "BUY"
    elif score <= -45:
        signal = "SELL"
    else:
        signal = "HOLD"
        
    return {
        "signal": signal,
        "confidence": min(round(confidence, 2), 100),
        "score": round(score, 2),
        "reasons": reasons
    }
