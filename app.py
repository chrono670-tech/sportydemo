"""
SportyBet Style Demo - For Fun Only
A playable sportsbook simulation with balance, bet slip, live odds updates, and history.
"""

import streamlit as st
import random
import time
from datetime import datetime, timedelta
from copy import deepcopy

# ---------------------- PAGE CONFIG ----------------------
st.set_page_config(
    page_title="SportyBet Demo",
    page_icon="⚽",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------------- CUSTOM CSS (SportyBet inspired) ----------------------
st.markdown("""
<style>
    .stApp {
        background-color: #0f1419;
        color: #e8e8e8;
    }
    
    .main-header {
        background: linear-gradient(90deg, #e30613 0%, #c40510 100%);
        padding: 12px 20px;
        border-radius: 8px;
        margin-bottom: 15px;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }
    
    .logo {
        font-size: 28px;
        font-weight: 800;
        color: white;
        letter-spacing: -0.5px;
    }
    
    .balance-box {
        background: #1a1f26;
        padding: 8px 16px;
        border-radius: 6px;
        border: 1px solid #2a3038;
        color: #00e676;
        font-weight: 600;
        font-size: 16px;
    }
    
    .match-card {
        background: #1a1f26;
        border: 1px solid #2a3038;
        border-radius: 8px;
        padding: 12px 16px;
        margin-bottom: 10px;
    }
    
    .match-header {
        display: flex;
        justify-content: space-between;
        font-size: 13px;
        color: #8b949e;
        margin-bottom: 8px;
    }
    
    .team-name {
        font-weight: 600;
        font-size: 15px;
        color: #e8e8e8;
    }
    
    .live-badge {
        background: #e30613;
        color: white;
        padding: 2px 8px;
        border-radius: 4px;
        font-size: 11px;
        font-weight: 700;
        animation: pulse 1.5s infinite;
    }
    
    @keyframes pulse {
        0% { opacity: 1; }
        50% { opacity: 0.6; }
        100% { opacity: 1; }
    }
    
    section[data-testid="stSidebar"] {
        background-color: #161b22;
    }
    
    .stButton > button {
        border-radius: 6px;
        font-weight: 600;
    }
    
    div[data-testid="stMetricValue"] {
        color: #00e676;
    }
</style>
""", unsafe_allow_html=True)

# ---------------------- INITIAL DATA ----------------------
def init_session():
    if "balance" not in st.session_state:
        st.session_state.balance = 10000.00
    
    if "bet_slip" not in st.session_state:
        st.session_state.bet_slip = []
    
    if "bet_history" not in st.session_state:
        st.session_state.bet_history = []
    
    if "matches" not in st.session_state:
        st.session_state.matches = generate_matches()
    
    if "last_odds_update" not in st.session_state:
        st.session_state.last_odds_update = time.time()
    
    if "page" not in st.session_state:
        st.session_state.page = "Home"
    
    if "auto_refresh" not in st.session_state:
        st.session_state.auto_refresh = True

def generate_matches():
    teams = [
        ("Manchester City", "Arsenal"),
        ("Liverpool", "Chelsea"),
        ("Real Madrid", "Barcelona"),
        ("Bayern Munich", "Dortmund"),
        ("PSG", "Marseille"),
        ("Inter Milan", "Juventus"),
        ("Ajax", "PSV"),
        ("Porto", "Benfica"),
        ("Sporting CP", "Braga"),
        ("Nigeria", "Ghana"),
        ("Egypt", "Senegal"),
        ("Morocco", "Ivory Coast"),
    ]
    
    leagues = [
        "Premier League", "La Liga", "Bundesliga", "Serie A",
        "Ligue 1", "Eredivisie", "Primeira Liga", "AFCON Qualifiers"
    ]
    
    matches = []
    now = datetime.now()
    
    for i, (home, away) in enumerate(teams):
        is_live = i < 4
        
        if is_live:
            minute = random.randint(12, 85)
            score_h = random.randint(0, 3)
            score_a = random.randint(0, 2)
            status = f"{minute}'"
            kickoff = now - timedelta(minutes=minute)
        else:
            score_h = score_a = None
            status = "Upcoming"
            kickoff = now + timedelta(hours=random.randint(1, 48), minutes=random.randint(0, 59))
        
        home_odds = round(random.uniform(1.45, 3.80), 2)
        draw_odds = round(random.uniform(2.90, 4.20), 2)
        away_odds = round(random.uniform(1.60, 4.50), 2)
        
        if home_odds > away_odds:
            home_odds, away_odds = away_odds, home_odds
        
        over_odds = round(random.uniform(1.65, 2.15), 2)
        under_odds = round(random.uniform(1.70, 2.25), 2)
        
        matches.append({
            "id": f"m{i+1}",
            "home": home,
            "away": away,
            "league": random.choice(leagues),
            "is_live": is_live,
            "status": status,
            "score_h": score_h,
            "score_a": score_a,
            "kickoff": kickoff,
            "odds": {
                "1": home_odds,
                "X": draw_odds,
                "2": away_odds,
                "O2.5": over_odds,
                "U2.5": under_odds,
            },
            "markets_count": random.randint(45, 180)
        })
    
    return matches

def update_odds():
    for match in st.session_state.matches:
        for key in match["odds"]:
            change = random.uniform(-0.08, 0.08)
            new_odds = match["odds"][key] + change
            match["odds"][key] = round(max(1.10, min(15.00, new_odds)), 2)
        
        if match["is_live"] and random.random() < 0.15:
            if random.random() < 0.5:
                match["score_h"] = (match["score_h"] or 0) + 1
            else:
                match["score_a"] = (match["score_a"] or 0) + 1
            
            try:
                current_min = int(match["status"].replace("'", ""))
                match["status"] = f"{min(90, current_min + random.randint(1, 3))}'"
            except:
                pass

def add_to_slip(match_id, selection, odds, label):
    st.session_state.bet_slip = [
        s for s in st.session_state.bet_slip 
        if not (s["match_id"] == match_id and s["selection"] == selection)
    ]
    
    match = next((m for m in st.session_state.matches if m["id"] == match_id), None)
    if not match:
        return
    
    st.session_state.bet_slip.append({
        "match_id": match_id,
        "home": match["home"],
        "away": match["away"],
        "selection": selection,
        "label": label,
        "odds": odds,
        "league": match["league"]
    })

def remove_from_slip(index):
    if 0 <= index < len(st.session_state.bet_slip):
        st.session_state.bet_slip.pop(index)

def place_bet(stake):
    if not st.session_state.bet_slip:
        st.warning("Bet slip is empty!")
        return False
    
    if stake < 10:
        st.error("Minimum stake is ₦10")
        return False
    
    if stake > st.session_state.balance:
        st.error("Insufficient balance!")
        return False
    
    total_odds = 1.0
    for sel in st.session_state.bet_slip:
        total_odds *= sel["odds"]
    
    potential_win = round(stake * total_odds, 2)
    
    st.session_state.balance -= stake
    st.session_state.balance = round(st.session_state.balance, 2)
    
    bet = {
        "id": f"BET{len(st.session_state.bet_history)+1:04d}",
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "selections": deepcopy(st.session_state.bet_slip),
        "stake": stake,
        "total_odds": round(total_odds, 2),
        "potential_win": potential_win,
        "status": "Open",
        "settled_at": None
    }
    
    st.session_state.bet_history.insert(0, bet)
    st.session_state.bet_slip = []
    
    st.success(f"✅ Bet placed! Potential win: ₦{potential_win:,.2f}")
    return True

def settle_bets():
    for bet in st.session_state.bet_history:
        if bet["status"] == "Open" and random.random() < 0.4:
            if random.random() < 0.45:
                bet["status"] = "Won"
                st.session_state.balance += bet["potential_win"]
                st.session_state.balance = round(st.session_state.balance, 2)
            else:
                bet["status"] = "Lost"
            bet["settled_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

# ---------------------- UI COMPONENTS ----------------------
def render_header():
    st.markdown(f"""
    <div class="main-header">
        <div class="logo">⚽ SportyBet <span style="font-size:14px;opacity:0.8">DEMO</span></div>
        <div class="balance-box">Balance: ₦{st.session_state.balance:,.2f}</div>
    </div>
    """, unsafe_allow_html=True)

def render_match(match):
    live_badge = '<span class="live-badge">LIVE</span>' if match["is_live"] else ""
    
    if match["is_live"]:
        score_text = f"<b>{match['score_h']} - {match['score_a']}</b> &nbsp; {match['status']}"
    else:
        score_text = match["kickoff"].strftime("%d/%m %H:%M")
    
    st.markdown(f"""
    <div class="match-card">
        <div class="match-header">
            <span>{match['league']}</span>
            <span>{live_badge} {score_text}</span>
        </div>
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:10px;">
            <div>
                <div class="team-name">{match['home']}</div>
                <div class="team-name">{match['away']}</div>
            </div>
            <div style="color:#8b949e; font-size:12px;">+{match['markets_count']}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    cols = st.columns([1, 1, 1, 1, 1, 1.2])
    odds = match["odds"]
    
    with cols[0]:
        if st.button(f"1\n{odds['1']}", key=f"{match['id']}_1", use_container_width=True):
            add_to_slip(match["id"], "1", odds["1"], f"{match['home']} Win")
            st.rerun()
    
    with cols[1]:
        if st.button(f"X\n{odds['X']}", key=f"{match['id']}_X", use_container_width=True):
            add_to_slip(match["id"], "X", odds["X"], "Draw")
            st.rerun()
    
    with cols[2]:
        if st.button(f"2\n{odds['2']}", key=f"{match['id']}_2", use_container_width=True):
            add_to_slip(match["id"], "2", odds["2"], f"{match['away']} Win")
            st.rerun()
    
    with cols[3]:
        if st.button(f"O2.5\n{odds['O2.5']}", key=f"{match['id']}_O", use_container_width=True):
            add_to_slip(match["id"], "O2.5", odds["O2.5"], "Over 2.5")
            st.rerun()
    
    with cols[4]:
        if st.button(f"U2.5\n{odds['U2.5']}", key=f"{match['id']}_U", use_container_width=True):
            add_to_slip(match["id"], "U2.5", odds["U2.5"], "Under 2.5")
            st.rerun()
    
    with cols[5]:
        st.caption(f"ID: {match['id']}")

def render_bet_slip():
    st.markdown("### Bet Slip")
    
    if not st.session_state.bet_slip:
        st.info("Click on odds to add selections")
        return
    
    total_odds = 1.0
    for i, sel in enumerate(st.session_state.bet_slip):
        total_odds *= sel["odds"]
        
        col1, col2 = st.columns([5, 1])
        with col1:
            st.markdown(f"""
            **{sel['home']} vs {sel['away']}**  
            {sel['label']} @ **{sel['odds']}**
            """)
        with col2:
            if st.button("✕", key=f"rm_{i}"):
                remove_from_slip(i)
                st.rerun()
        st.divider()
    
    st.markdown(f"**Total Odds:** `{round(total_odds, 2)}`")
    
    stake = st.number_input("Stake (₦)", min_value=10.0, max_value=float(st.session_state.balance), 
                            value=100.0, step=10.0, key="stake_input")
    
    potential = round(stake * total_odds, 2)
    st.markdown(f"**Potential Win:** ₦{potential:,.2f}")
    
    if st.button("🎯 Place Bet", type="primary", use_container_width=True):
        if place_bet(stake):
            time.sleep(0.5)
            st.rerun()

# ---------------------- PAGES ----------------------
def page_home():
    st.subheader("🔥 Highlights")
    
    if st.session_state.auto_refresh and time.time() - st.session_state.last_odds_update > 8:
        update_odds()
        st.session_state.last_odds_update = time.time()
    
    col_refresh, col_auto = st.columns([1, 3])
    with col_refresh:
        if st.button("🔄 Refresh Odds"):
            update_odds()
            st.session_state.last_odds_update = time.time()
            st.rerun()
    with col_auto:
        st.session_state.auto_refresh = st.checkbox("Auto-update odds (every ~8s)", value=st.session_state.auto_refresh)
    
    st.markdown("---")
    
    left, right = st.columns([2.6, 1])
    
    with left:
        live_matches = [m for m in st.session_state.matches if m["is_live"]]
        upcoming = [m for m in st.session_state.matches if not m["is_live"]]
        
        if live_matches:
            st.markdown("### 🔴 Live Now")
            for m in live_matches:
                render_match(m)
        
        st.markdown("### 📅 Upcoming")
        for m in upcoming:
            render_match(m)
    
    with right:
        render_bet_slip()

def page_live():
    st.subheader("🔴 Live Betting")
    
    if st.session_state.auto_refresh and time.time() - st.session_state.last_odds_update > 6:
        update_odds()
        st.session_state.last_odds_update = time.time()
    
    if st.button("🔄 Refresh Live Odds"):
        update_odds()
        st.rerun()
    
    live_matches = [m for m in st.session_state.matches if m["is_live"]]
    
    if not live_matches:
        st.info("No live matches at the moment.")
        return
    
    left, right = st.columns([2.6, 1])
    
    with left:
        for m in live_matches:
            render_match(m)
    
    with right:
        render_bet_slip()

def page_history():
    st.subheader("📜 Bet History")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("🎲 Settle Random Bets (for fun)"):
            settle_bets()
            st.rerun()
    with col2:
        open_count = sum(1 for b in st.session_state.bet_history if b["status"] == "Open")
        st.metric("Open Bets", open_count)
    with col3:
        won = sum(1 for b in st.session_state.bet_history if b["status"] == "Won")
        st.metric("Won", won)
    
    if not st.session_state.bet_history:
        st.info("No bets placed yet.")
        return
    
    for bet in st.session_state.bet_history:
        status_color = {
            "Open": "🔵",
            "Won": "🟢",
            "Lost": "🔴"
        }.get(bet["status"], "⚪")
        
        with st.expander(f"{status_color} {bet['id']} | ₦{bet['stake']} → ₦{bet['potential_win']} | {bet['status']}"):
            st.write(f"**Placed:** {bet['timestamp']}")
            if bet["settled_at"]:
                st.write(f"**Settled:** {bet['settled_at']}")
            
            st.write(f"**Total Odds:** {bet['total_odds']}")
            
            for sel in bet["selections"]:
                st.markdown(f"- {sel['home']} vs {sel['away']} → **{sel['label']}** @ {sel['odds']}")

def page_account():
    st.subheader("👤 Account")
    
    st.metric("Current Balance", f"₦{st.session_state.balance:,.2f}")
    
    st.markdown("---")
    st.markdown("### Quick Actions")
    
    col1, col2 = st.columns(2)
    
    with col1:
        deposit = st.number_input("Deposit Amount (₦)", min_value=100.0, value=1000.0, step=100.0)
        if st.button("💰 Deposit (Demo)"):
            st.session_state.balance += deposit
            st.session_state.balance = round(st.session_state.balance, 2)
            st.success(f"Deposited ₦{deposit:,.2f}")
            time.sleep(0.5)
            st.rerun()
    
    with col2:
        if st.button("🔄 Reset Balance to ₦10,000"):
            st.session_state.balance = 10000.00
            st.success("Balance reset!")
            st.rerun()
    
    st.markdown("---")
    st.info("""
    This is a **fun simulation** only.  
    - Odds move randomly every few seconds  
    - Bets are not real  
    - Use "Settle Random Bets" on History page to simulate results  
    - Starting balance: ₦10,000  
    """)

# ---------------------- MAIN ----------------------
def main():
    init_session()
    render_header()
    
    with st.sidebar:
        st.markdown("### Navigation")
        page = st.radio(
            "Go to",
            ["Home", "Live", "Bet History", "Account"],
            index=["Home", "Live", "Bet History", "Account"].index(st.session_state.page),
            label_visibility="collapsed"
        )
        st.session_state.page = page
        
        st.markdown("---")
        st.markdown(f"**Balance**  \n₦{st.session_state.balance:,.2f}")
        
        st.markdown("---")
        st.caption("SportyBet Demo • For Fun Only  \nNo real money • No real odds")
    
    if page == "Home":
        page_home()
    elif page == "Live":
        page_live()
    elif page == "Bet History":
        page_history()
    elif page == "Account":
        page_account()

if __name__ == "__main__":
    main()
