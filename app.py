# app.py
import streamlit as st

from prices import get_market_data
from calendar_ff import get_high_impact_usd_events
from news_rss import get_risk_headlines
from scoring import compute_risk, label_for_score

# Optional autorefresh (works if installed)
try:
    from streamlit_autorefresh import st_autorefresh
    st_autorefresh(interval=60_000, key="refresh")  # 60s
except Exception:
    pass

st.set_page_config(page_title="Market Risk Dashboard", layout="wide")

st.title("Market Risk Dashboard (Free)")

# Pull data
market = get_market_data()
events = get_high_impact_usd_events()
top_headlines, more_headlines = get_risk_headlines()

# Score
all_headlines = top_headlines + more_headlines
score, reasons = compute_risk(events=events, market=market, headlines=all_headlines)
state = label_for_score(score)

# Header band
colA, colB, colC = st.columns([2, 1, 2])
with colA:
    st.subheader(f"RISK STATE: {state}")
with colB:
    st.metric("Score", f"{score}/100")
with colC:
    if reasons:
        st.caption("Reasons")
        for r in reasons[:6]:
            st.write(f"- {r}")

st.divider()

# Layout
left, mid, right = st.columns([1.2, 1.2, 1.6])

with left:
    st.subheader("Market Stress (Proxies)")
    st.write("QQQ = proxy NQ, SPY = proxy ES, ^VIX = vol")
    for k in ["QQQ", "SPY", "^VIX"]:
        if k in market:
            st.metric(
                k,
                f'{market[k]["price"]}',
                f'{market[k]["change_pct"]:+.2f}%',
            )

    st.caption("If yfinance is delayed/unavailable, values can be stale.")

with mid:
    st.subheader("High Impact USD Events (Today)")
    if not events:
        st.write("None detected (or scraper blocked).")
    else:
        for e in events[:30]:
            st.write(f"- {e}")
    st.caption("Source: ForexFactory calendar (scrape). Can break anytime.")
    st.divider()
    st.subheader("Quick Links")
    st.markdown("- [ForexFactory Calendar](https://www.forexfactory.com/calendar)")
    st.markdown("- [Google News (Markets)](https://news.google.com/search?q=stock%20market)")
    st.markdown("- [TradingView QQQ](https://www.tradingview.com/symbols/NASDAQ-QQQ/)")
    st.markdown("- [TradingView SPY](https://www.tradingview.com/symbols/AMEX-SPY/)")


with right:
    st.subheader("Risk Headlines (RSS cluster)")

    if not top_headlines and not more_headlines:
        st.write("No matches.")
    else:
        # Show 5–10 latest at the top (static)
        for item in top_headlines[:10]:
            title = item.get("title", "link")
            link = item.get("link", "")
            st.markdown(f"- [{title}]({link})")

        # Scrollable box for the rest
        if more_headlines:
            st.markdown("**More**")
            items_html = "\n".join(
                f'<li><a href="{i["link"]}" target="_blank" rel="noopener noreferrer">{i["title"]}</a></li>'
                for i in more_headlines
            )
            st.markdown(
                f"""
                <div style="height: 320px; overflow-y: auto; border: 1px solid #333; padding: 10px; border-radius: 8px;">
                    <ul style="margin: 0; padding-left: 18px;">
                        {items_html}
                    </ul>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.caption("Source: Google News RSS + keyword filter.")
