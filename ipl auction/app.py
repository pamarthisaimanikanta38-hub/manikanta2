import streamlit as st
import pandas as pd
import os
import time
from streamlit_autorefresh import st_autorefresh
from PIL import Image

# ------------------ LOGIN SYSTEM ------------------
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

def login():
    st.markdown("<h1 style='text-align:center;color:gold;'>🔐 IPL Auction Login</h1>", unsafe_allow_html=True)
    user = st.text_input("Username")
    pwd = st.text_input("Password", type="password")
    if st.button("Login", use_container_width=True):
        if user != "" and pwd != "":
            st.session_state.logged_in = True
            st.session_state.username = user
            st.success(f"Welcome {user} 🎉")
            st.rerun()
        else:
            st.error("Enter username & password")

if not st.session_state.logged_in:
    login()
    st.stop()

# ------------------ PLAYER IMAGES ------------------
player_images = {
    "MS Dhoni": r"C:\Users\Shanmukha Priya\Downloads\dhoni.PNG",
    "Rohit Sharma": r"C:\Users\Shanmukha Priya\Downloads\rohit.PNG",
    "Virat Kohli": r"C:\Users\Shanmukha Priya\Downloads\kohli.PNG",
    "Hardik Pandya": r"C:\Users\Shanmukha Priya\Downloads\hardik.PNG",
    "Ravindra Jadeja": r"C:\Users\Shanmukha Priya\Downloads\jadeja.PNG",
    "KL Rahul": r"C:\Users\Shanmukha Priya\Downloads\rahul.PNG",
    "Jasprit Bumrah": r"C:\Users\Shanmukha Priya\Downloads\bumrah.PNG",
    "Mohammed Shami": r"C:\Users\Shanmukha Priya\Downloads\shami.PNG"
}

# ------------------ TEAM LOGOS ------------------
team_logos = {
    "SRH": r"C:\Users\Shanmukha Priya\Downloads\srh.png",
    "CSK": r"C:\Users\Shanmukha Priya\Downloads\csk.png",
    "MI": r"C:\Users\Shanmukha Priya\Downloads\mi.png",
    "RCB": r"C:\Users\Shanmukha Priya\Downloads\rcb.png"
}

# ------------------ TEAMS ------------------
if "teams" not in st.session_state:
    st.session_state.teams = {
        "SRH": {"name":"Sunrisers Hyderabad","purse":1000,"players":[],"color":"#ff4b00"},
        "CSK": {"name":"Chennai Super Kings","purse":1000,"players":[],"color":"#fddb00"},
        "MI": {"name":"Mumbai Indians","purse":1000,"players":[],"color":"#0056a6"},
        "RCB": {"name":"Royal Challengers Bengaluru","purse":1000,"players":[],"color":"#d50032"}
    }

# ------------------ FUNCTIONS ------------------
def update_budget(team, price):
    st.session_state.teams[team]["purse"] -= price

def add_player(team, player):
    st.session_state.teams[team]["players"].append(player)

# ------------------ PAGE CONFIG ------------------
st.set_page_config(layout="wide")

# ------------------ UI STYLE ------------------
st.markdown("""
<style>
.stApp{
background: linear-gradient(120deg,#020617,#0f172a,#1e293b);
color:white;
}
.title{
text-align:center;
font-size:50px;
color:gold;
font-weight:bold;
text-shadow:0 0 20px gold;
}
.player-card{
background:#1e293b;
padding:30px;
border-radius:20px;
text-align:center;
box-shadow:0 0 25px gold;
animation: spotlight 2s infinite alternate;
position:relative;
}
.player-card:before{
content:"";
position:absolute;
top:-20px;
left:50%;
transform:translateX(-50%);
width:220px;
height:20px;
background:radial-gradient(circle, gold 10%, transparent 70%);
filter:blur(10px);
}
@keyframes spotlight{
0%{box-shadow:0 0 10px gold;}
100%{box-shadow:0 0 40px orange;}
}
div.stButton > button{
height:55px;
font-size:18px;
border-radius:10px;
}
</style>
""", unsafe_allow_html=True)

st.markdown("<h1 class='title'>🏏 IPL AUCTION LIVE</h1>", unsafe_allow_html=True)

# 👤 USER DISPLAY
st.write(f"👤 Logged in as: {st.session_state.username}")

# ------------------ AUTO REFRESH ------------------
st_autorefresh(interval=1000, key="auction")

# ------------------ LOAD PLAYERS ------------------
players = pd.read_csv("players.csv")

if "index" not in st.session_state:
    st.session_state.index = 0
    st.session_state.price = players.iloc[0]["base_price"]
    st.session_state.winner = None
    st.session_state.sold = False
    st.session_state.timer_start = time.time()
    st.session_state.history = []

player = players.iloc[st.session_state.index]

left, center, right = st.columns([2,6,2])

# ------------------ TEAM PANEL ------------------
st.write("## 🏏 Teams")

teams_data = st.session_state.teams  # Must define this before loop
team_cols = st.columns(4)

for i, team in enumerate(teams_data):
    with team_cols[i]:
        logo = team_logos.get(team, "")
        if logo and os.path.isfile(logo):
            st.image(logo, width=80)

        st.markdown(f"### {teams_data[team]['name']}")
        purse = teams_data[team]["purse"]
        percent = purse / 1000
        st.write(f"💰 ₹{purse}")
        st.progress(percent)
        st.write("Players:", len(teams_data[team]["players"]))

        if st.button(f"Raise Paddle {team}", key=f"bid_{team}", use_container_width=True):
            bid = st.session_state.price + 20
            if purse >= bid:
                st.session_state.price = bid
                st.session_state.winner = team
                st.session_state.timer_start = time.time()
                st.session_state.history.append(
                    f"🏏 {teams_data[team]['name']} bids ₹{bid}"
                )

# ------------------ PLAYER CARD ------------------
with center:
    st.markdown("<div class='player-card'>", unsafe_allow_html=True)
    st.subheader(player["name"])

    img_path = player_images.get(player["name"], "")
    if img_path and os.path.isfile(img_path):
        img = Image.open(img_path)
        st.image(img, width=250)

    st.markdown(f"### 💰 Current Price: ₹{st.session_state.price}")

    total_time = 10
    elapsed = int(time.time() - st.session_state.timer_start)
    time_left = total_time - elapsed

    if not st.session_state.sold:
        if time_left > 0:
            progress = int((time_left / total_time) * 360)
            st.markdown(f"""
            <div style="display:flex;justify-content:center">
            <div style="
            width:140px;
            height:140px;
            border-radius:50%;
            background:conic-gradient(gold {progress}deg,#1e293b 0deg);
            display:flex;
            align-items:center;
            justify-content:center;
            font-size:32px;
            font-weight:bold;
            color:white;
            ">
            {time_left}
            </div>
            </div>
            """, unsafe_allow_html=True)
        else:
            if st.session_state.winner:
                winner = st.session_state.winner
                price = st.session_state.price
                add_player(winner, player["name"])
                update_budget(winner, price)

                st.markdown(f"""
                <div style="text-align:center;font-size:40px;color:gold;">
                🔨 SOLD to {st.session_state.teams[winner]['name']} for ₹{price}
                </div>
                """, unsafe_allow_html=True)

                st.session_state.history.append(
                    f"{player['name']} SOLD to {st.session_state.teams[winner]['name']} ₹{price}"
                )
            else:
                st.warning("❌ No bids received")

            st.session_state.sold = True
            st.session_state.sold_time = time.time()
    else:
        st.markdown("### ⏸ Next player loading...")
        if time.time() - st.session_state.sold_time > 5:
            st.session_state.index += 1
            if st.session_state.index < len(players):
                st.session_state.price = players.iloc[st.session_state.index]["base_price"]
                st.session_state.winner = None
                st.session_state.sold = False
                st.session_state.timer_start = time.time()
                st.rerun()
            else:
                st.success("🏆 Auction Finished!")
    st.markdown("</div>", unsafe_allow_html=True)

# ------------------ LIVE BIDS ------------------
with right:
    st.subheader("📊 Live Bids")
    for h in st.session_state.history[::-1]:
        st.write(h)

# ------------------ FINAL SQUADS ------------------
st.write("---")
with st.expander("🏆 Final Squads"):
    for t in st.session_state.teams:
        st.write("###", st.session_state.teams[t]["name"])
        for p in st.session_state.teams[t]["players"]:
            st.write("•", p)

# ------------------ LEADERBOARD ------------------
st.write("---")
st.subheader("📊 Leaderboard")
leaderboard = []
for t in st.session_state.teams:
    team_data = st.session_state.teams[t]
    leaderboard.append({
        "Team": team_data["name"],
        "Players": len(team_data["players"]),
        "Remaining Purse": team_data["purse"]
    })

df = pd.DataFrame(leaderboard)
df = df.sort_values(by=["Players", "Remaining Purse"], ascending=[False, False]).reset_index(drop=True)
df.index = df.index + 1
st.dataframe(df, use_container_width=True)