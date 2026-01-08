import streamlit as st
import time
import pandas as pd
import streamlit.components.v1 as components

# Import Modules
from modules import market_data, news_scraper, sentiment, institutional, arbitrage

# Page Config
st.set_page_config(
    page_title="Indian Stock Intelligence",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Load CSS
with open("assets/style.css") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# Session State Initialization
if "selected_stock" not in st.session_state:
    st.session_state.selected_stock = None
if "last_refresh" not in st.session_state:
    st.session_state.last_refresh = time.time()
    
# Initialize global resources
@st.cache_resource
def get_sentiment_model():
    return sentiment.load_sentiment_model()

sentiment_pipe = get_sentiment_model()

# Header / Search
col1, col2, col3 = st.columns([1, 2, 1])

with col2:
    if st.session_state.selected_stock is None:
        st.markdown("<h1 style='text-align: center; color: #4CAF50;'>Indian Stock Intelligence</h1>", unsafe_allow_html=True)
        st.markdown("<p style='text-align: center;'>Real-Time Sentiment & Arbitrage System for NSE/BSE</p>", unsafe_allow_html=True)
    
    # Search Bar
    # We use a selectbox acting as a search with autocomplete
    stock_options = market_data.STOCKS_DB
    options_map = {f"{s['name']} ({s['symbol']})": s for s in stock_options}
    
    selected_label = st.selectbox(
        "Search for a Stock or Index:",
        options=[""] + list(options_map.keys()),
        index=0,
        placeholder="Type to search (e.g., Reliance)...",
        label_visibility="collapsed" if st.session_state.selected_stock else "visible"
    )

    if selected_label and selected_label != "":
        st.session_state.selected_stock = options_map[selected_label]

# Main Interface
if st.session_state.selected_stock:
    stock = st.session_state.selected_stock
    
    # Fetch Data
    with st.spinner("Fetching Real-Time Data..."):
        # 1. Market Data
        m_data = market_data.get_stock_data(stock)
        
        # 2. News & Sentiment
        raw_news = news_scraper.fetch_news(stock["name"])
        processed_news, sentiment_score = sentiment.analyze_sentiment(raw_news, sentiment_pipe)
        
        # Extract detected investor actions for signal logic
        detected_actions = [n['investor_action'] for n in raw_news if n.get('investor_action')]
        
        # 3. Institutional & Promoter
        inst_data = institutional.get_institutional_activity()
        prom_data = institutional.get_promoter_activity(stock["symbol"])
        
        # 4. Signal Logic
        decision = arbitrage.calculate_signal(m_data, sentiment_score, inst_data, prom_data, detected_actions)

    # Layout: Top Bar (Price & Signal) -> Split (Chart | Intelligence)
    
    # Top Metrics Bar
    m1, m2, m3, m4, m5 = st.columns(5)
    
    if m_data:
        m1.metric("LTP", f"₹ {m_data['ltp']}", f"{m_data['change']} ({m_data['change_pct']}%)")
        m2.metric("Day Average", f"₹ {m_data['day_avg']}")
    else:
        m1.metric("LTP", "Error", "0.00")
    
    # Signal Badge
    sig_color = "signal-hold"
    if decision["signal"] == "BUY": sig_color = "signal-buy"
    elif decision["signal"] == "SELL": sig_color = "signal-sell"
    
    m3.markdown(f"<div class='{sig_color}'>SIGNAL: {decision['signal']}</div>", unsafe_allow_html=True)
    m4.metric("Confidence", f"{decision['confidence']}%")
    m5.metric("Sentiment", f"{sentiment_score}", delta_color="normal")

    st.markdown("---")
    
    # Split Layout
    left_col, right_col = st.columns([2, 1])
    
    with left_col:
        st.subheader("Real-Time Chart")
        # TradingView Widget
        # Using a reliable HTML embed for TradingView Advanced Chart
        tv_symbol = stock["tv_symbol"] # e.g., NSE:RELIANCE
        
        tv_html = f"""
        <div class="tradingview-widget-container" style="height:500px;width:100%">
          <div id="tradingview_chart" style="height:calc(100% - 32px);width:100%"></div>
          <script type="text/javascript" src="https://s3.tradingview.com/tv.js"></script>
          <script type="text/javascript">
          new TradingView.widget(
          {{
          "autosize": true,
          "symbol": "{tv_symbol}",
          "interval": "D",
          "timezone": "Asia/Kolkata",
          "theme": "dark",
          "style": "1",
          "locale": "in",
          "enable_publishing": false,
          "allow_symbol_change": false,
          "container_id": "tradingview_chart"
          }}
          );
          </script>
        </div>
        """
        components.html(tv_html, height=500)
        
        # Signal Reasoning
        st.subheader("Arbitrage Logic Analysis")
        for reason in decision["reasons"]:
            st.write(f"• {reason}")
            
    with right_col:
        st.subheader("Intelligence Feed")
        
        # Institutional Activity
        st.markdown("##### 🏛 Institutional Activity")
        
        # FII Data
        fii_net_color = "green" if inst_data['fii_net'] > 0 else ("red" if inst_data['fii_net'] < 0 else "gray")
        st.markdown(f"""
        <div style='background-color: #1e1e1e; padding: 10px; border-radius: 5px; margin-bottom: 10px;'>
            <strong style='color: #4CAF50;'>FII (Foreign Institutional Investors)</strong><br>
            <small>Buy: ₹ {inst_data['fii_buy']} Cr | Sell: ₹ {inst_data['fii_sell']} Cr</small><br>
            <strong style='color: {fii_net_color};'>Net: ₹ {inst_data['fii_net']} Cr</strong>
        </div>
        """, unsafe_allow_html=True)
        
        # DII Data
        dii_net_color = "green" if inst_data['dii_net'] > 0 else ("red" if inst_data['dii_net'] < 0 else "gray")
        st.markdown(f"""
        <div style='background-color: #1e1e1e; padding: 10px; border-radius: 5px; margin-bottom: 10px;'>
            <strong style='color: #2196F3;'>DII (Domestic Institutional Investors)</strong><br>
            <small>Buy: ₹ {inst_data['dii_buy']} Cr | Sell: ₹ {inst_data['dii_sell']} Cr</small><br>
            <strong style='color: {dii_net_color};'>Net: ₹ {inst_data['dii_net']} Cr</strong>
        </div>
        """, unsafe_allow_html=True)
        
        # Status and Promoter
        st.info(f"📊 Status: {inst_data['status']} | ⏰ Updated: {inst_data['timestamp']}")
        st.text(f"👔 Promoter Action: {prom_data['promoter_action']}")
        
        st.markdown("---")
        
        # News Feed
        st.subheader("Latest News & Sentiment")
        
        if not processed_news or len(processed_news) == 0:
            st.warning("⚠️ No news articles found for this stock. This could be due to API limitations or network issues.")
        
        for news in processed_news:
            s_label = news.get('sentiment_label', 'neutral')
            s_color = "gray"
            if s_label == 'positive': s_color = "green"
            elif s_label == 'negative': s_color = "red"
            
            # Investor Action Badge
            investor_html = ""
            if news.get('investor_action'):
                investor_html = f"<span style='background-color: #ff9800; color: black; padding: 2px 5px; border-radius: 3px; font-size: 0.7em; font-weight: bold; margin-right: 5px;'>{news['investor_action'].upper()}</span>"
            
            # Preferred Source Badge
            source_html = f"<small style='color: #aaa;'>{news['published']} | {news['source']}</small>"
            if news.get('is_preferred'):
                source_html = f"<small style='color: #4CAF50;'>⭐ {news['published']} | {news['source']}</small>"

            st.markdown(f"""
            <div style='background-color: #262730; padding: 10px; border-radius: 5px; margin-bottom: 10px; border-left: 4px solid {s_color};'>
                {source_html}<br>
                <a href='{news['link']}' target='_blank' style='color: white; text-decoration: none; font-weight: bold;'>{news['title']}</a><br>
                {investor_html}<span style='color: {s_color}; font-size: 0.8em;'>{s_label.upper()} ({news['sentiment_score']})</span>
            </div>
            """, unsafe_allow_html=True)

    # Auto-Refresh Logic (Simulated Real-Time)
    # Rerun every 30 seconds
    time.sleep(30)
    st.rerun()

else:
    # Landing Page suggestions
    st.markdown("<div style='height: 200px;'></div>", unsafe_allow_html=True)
    st.markdown("<h3 style='text-align: center; color: #666;'>Search above to begin tracking...</h3>", unsafe_allow_html=True)
