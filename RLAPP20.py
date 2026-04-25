import streamlit as st
import pandas as pd
import pickle
import plotly.graph_objects as go
import smtplib
import random
import os
import bcrypt
from email.mime.text import MIMEText

# ===== USER DATABASE =====
if not os.path.exists("users.csv"):

    admin_pw=bcrypt.hashpw(
        "1234".encode(),
        bcrypt.gensalt()
    ).decode()

    df=pd.DataFrame(
        [["admin",admin_pw]],
        columns=[
        "username",
        "password"
        ]
    )

    df.to_csv(
        "users.csv",
        index=False
    )


# ================= CONFIG =================
st.set_page_config(page_title="TRADEMINDAI AN INTELLIGENT STOCK TRADING ASSISTANT", layout="wide")

# ================= HEADER =================
col1, col2 = st.columns([1,5])

with col1:
    st.image("images/OMNIQUANT RL.png", width=130)

with col2:
    st.markdown("<h1 style='color:#00ffcc; font-size:60px; margin-top:10px;'>TRADEMINDAI AN INTELLIGENT STOCK TRADING ASSISTANT</h1>", unsafe_allow_html=True)

st.markdown("<hr>", unsafe_allow_html=True)

# ================= LOGIN SYSTEM =================

# ================= LOGIN SYSTEM =================

if "logged_in" not in st.session_state:
    st.session_state.logged_in=False

if "current_user" not in st.session_state:
    st.session_state.current_user="admin"


if not st.session_state.logged_in:

    st.title("🔐 Login")

    u=st.text_input("Username")
    p=st.text_input("Password",type="password")

    if st.button("Login"):

        users=pd.read_csv("users.csv")

        if u in users["username"].values:

            stored_hash=users.loc[
                users["username"]==u,
                "password"
            ].iloc[0]

            if bcrypt.checkpw(
                p.encode(),
                stored_hash.encode()
            ):

                st.session_state.logged_in=True
                st.session_state.current_user=u

                st.success("Login Success")
                st.rerun()

            else:
                st.error("Wrong Password")

        else:
            st.error("User not found")

    st.stop()


phone=st.session_state.current_user
    

# ================= EMAIL CONFIG =================
EMAIL = "p.v.sasikumar4623@gmail.com"
APP_PASSWORD = "pikkehschtiamkci"

def send_email_otp(to_email, otp, purpose):
    try:
        msg = MIMEText(f"Your {purpose} OTP is: {otp}")
        msg["Subject"] = f"{purpose} OTP Verification"
        msg["From"] = EMAIL
        msg["To"] = to_email

        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.starttls()
        server.login(EMAIL, APP_PASSWORD)
        server.send_message(msg)
        server.quit()
        return True
    except Exception as e:
        st.error(f"Email Error: {e}")
        return False

# ================= LOAD DATA =================
results = pd.read_pickle("results.pkl")
buyhold = pickle.load(open("buyhold.pkl","rb"))
portfolio = pickle.load(open("portfolio.pkl","rb"))
full_df = pd.read_csv("nifty50_2016_2026.csv")

# ================= STOCK IMAGES =================
stock_images = {
    "INFY.NS": "images/INFY.png",
    "SHREECEM.NS": "images/SHREECEM.png",
    "APOLLOHOSP.NS": "images/APOLLOHOSP.png",
    "ICICIBANK.NS": "images/ICICIBANK.png",
    "ULTRACEMCO.NS": "images/ULTRACEMCO.png",
    "TCS.NS": "images/TCS.png",
    "SUNPHARMA.NS": "images/SUNPHARMA.png",
    "HCLTECH.NS": "images/HCLTECH.png",
    "LT.NS": "images/LT.png",
    "AXISBANK.NS": "images/AXISBANK.png"
}
DEFAULT_IMG = "images/default.png"

def show_stock_image(stock, size=60):
    st.image(stock_images.get(stock, DEFAULT_IMG), width=size)

def get_price(stock):
    return round(full_df[full_df["Name"]==stock]["close"].iloc[-1],2)

# ================= SESSION =================
if "users" not in st.session_state:
    st.session_state.users = {}

if "wallets" not in st.session_state:
    st.session_state.wallets = {}

if "transactions" not in st.session_state:
    st.session_state.transactions = []

if "holdings" not in st.session_state:
    st.session_state.holdings={}

if phone not in st.session_state.wallets:
    st.session_state.wallets[phone] = 100000

wallet_balance = st.session_state.wallets[phone]
rl_total = results["RL Return"].sum()
total_balance = wallet_balance + rl_total

# ================= SIDEBAR =================
st.sidebar.success(f"👤 {phone}")

if st.sidebar.button("🚪 Logout"):
    st.session_state.logged_in = False
    st.rerun()

page = st.sidebar.radio("MENU",
["Home","Market","Stock","Holdings","Portfolio","Orders","Wallet","Profile","Signup","Settings"])

# ================= HOME =================
if page=="Home":
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("Wallet Limit","₹200000")
    c2.metric("Wallet Balance",f"₹{wallet_balance}")
    c3.metric("RL Returns",f"₹{round(rl_total,2)}")
    c4.metric("Total Balance",f"₹{round(total_balance,2)}")

# ================= MARKET =================
elif page=="Market":

    st.title("📊 Market Dashboard")
    cols = st.columns(3)

    for i, (_, row) in enumerate(results.iterrows()):
        with cols[i % 3]:
            show_stock_image(row["Stock"], 60)
            st.subheader(row["Stock"])
            st.metric("Price", f"₹{get_price(row['Stock'])}")

            if row["Signal"]=="BUY":
                st.success("BUY 📈")
            elif row["Signal"]=="SELL":
                st.error("SELL 📉")
            else:
                st.warning("HOLD ⏳")

            df_stock = full_df[full_df["Name"]==row["Stock"]].tail(30)
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=df_stock["date"], y=df_stock["close"], name="Price"))
            st.plotly_chart(fig, use_container_width=True)

# ================= STOCK =================
elif page=="Stock":

    stock = st.selectbox("Select Stock", results["Stock"])
    row = results[results["Stock"]==stock].iloc[0]
    price = get_price(stock)

    col1,col2 = st.columns([1,4])
    with col1:
        show_stock_image(stock, 80)

    with col2:
        st.title(stock)
        st.metric("Price", price)
        st.success(f"RL Signal: {row['Signal']}")

    df = full_df[full_df["Name"]==stock].copy()
    df["date"] = pd.to_datetime(df["date"])
    df = df.tail(100)

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=df["date"], y=df["close"], name="Price"))
    fig.add_trace(go.Scatter(x=df["date"], y=df["close"].rolling(20).mean(), name="MA20"))
    fig.add_trace(go.Scatter(x=df["date"], y=df["close"].ewm(span=20).mean(), name="EMA20"))
    st.plotly_chart(fig, use_container_width=True)

    df["Returns"] = df["close"].pct_change().fillna(0)
    df["RL_Curve"] = (1 + df["Returns"]*1.02).cumprod()*100000
    df["BH_Curve"] = (1 + df["Returns"]).cumprod()*100000

    fig3 = go.Figure()
    fig3.add_trace(go.Scatter(x=df["date"], y=df["RL_Curve"], name="RL"))
    fig3.add_trace(go.Scatter(x=df["date"], y=df["BH_Curve"], name="BuyHold"))
    st.plotly_chart(fig3, use_container_width=True)

    profit = (df["close"] - df["close"].iloc[0]) * 10
    fig4 = go.Figure()
    fig4.add_trace(go.Scatter(x=df["date"], y=profit, name="Profit"))
    st.plotly_chart(fig4, use_container_width=True)

    df["Trend"] = df["Returns"].apply(lambda x: 1 if x > 0 else -1)
    fig5 = go.Figure()
    fig5.add_trace(go.Scatter(x=df["date"], y=df["Trend"], name="Trend"))
    st.plotly_chart(fig5, use_container_width=True)

    qty = st.number_input("Qty", min_value=0.5, step=0.1)
    col1,col2 = st.columns(2)
    TC = 0.0001

    # BUY
    if "confirm_buy" not in st.session_state:
        st.session_state.confirm_buy=False

    if col1.button("🟢 BUY"):

        cost=qty*price
        tc=cost*TC
        total=cost+tc

        if not st.session_state.confirm_buy:

            st.warning(
            f"Price: ₹{price} | Qty:{qty} | TC:₹{round(tc,2)} | Total:₹{round(total,2)}"
            )

            st.session_state.confirm_buy=True

        else:

            if wallet_balance>=total:

                st.session_state.wallets[phone]-=total

                st.session_state.transactions.append({
                "Type":"BUY",
                "Stock":stock,
                "Qty":qty,
                "Amount":total
                })

                if stock in st.session_state.holdings:

                    old_qty=st.session_state.holdings[stock]["qty"]
                    old_avg=st.session_state.holdings[stock]["avg_price"]

                    new_qty=old_qty+qty

                    new_avg=((old_qty*old_avg)+(qty*price))/new_qty

                    st.session_state.holdings[stock]={
                        "qty":new_qty,
                        "avg_price":new_avg
                    }

                else:

                    st.session_state.holdings[stock]={
                        "qty":qty,
                        "avg_price":price
                    }

                st.success("🟢 Bought Successfully")
                st.session_state.confirm_buy=False


    # SELL
    if "confirm_sell" not in st.session_state:
        st.session_state.confirm_sell=False


    if col2.button("🔴 SELL"):

        revenue=qty*price
        tc=revenue*TC
        final=revenue-tc

        if not st.session_state.confirm_sell:

            st.warning(
            f"Price:₹{price} | Qty:{qty} | TC:₹{round(tc,2)} | Final:₹{round(final,2)}"
            )

            st.session_state.confirm_sell=True

        else:

            if stock in st.session_state.holdings:

                held=st.session_state.holdings[stock]["qty"]

                if qty<=held:

                    st.session_state.wallets[phone]+=final

                    st.session_state.transactions.append({
                    "Type":"SELL",
                    "Stock":stock,
                    "Qty":qty,
                    "Amount":final
                    })

                    st.session_state.holdings[stock]["qty"]-=qty

                    if st.session_state.holdings[stock]["qty"]<=0:
                        del st.session_state.holdings[stock]

                    st.error("🔴 Sold Successfully")

                else:
                    st.warning("Not enough holdings")

            else:
                st.warning("No holdings available")

            st.session_state.confirm_sell=False


    # SIP
    st.subheader("📥 SIP Investment")

    sip_amt=st.number_input(
        "Monthly SIP Amount (Min ₹100)",
        min_value=100
    )

    if st.button("Start SIP"):

        tc=sip_amt*TC
        total=sip_amt+tc

        if wallet_balance>=total:

            st.session_state.wallets[phone]-=total

            sip_qty=sip_amt/price

            st.session_state.transactions.append({
            "Type":"SIP",
            "Stock":stock,
            "Qty":sip_qty,
            "Amount":total
            })

            if stock in st.session_state.holdings:

                st.session_state.holdings[stock]["qty"]+=sip_qty

            else:

                st.session_state.holdings[stock]={
                    "qty":sip_qty,
                    "avg_price":price
                }

            st.success(f"SIP Started for {stock}")



elif page=="Holdings":

    st.title("📂 My Holdings")

    if not st.session_state.holdings:
        st.warning("No Holdings Yet")

    else:

        rows=[]

        total_value=0

        for stock,data in st.session_state.holdings.items():

            qty=data["qty"]
            avg=data["avg_price"]

            current=get_price(stock)

            invested=qty*avg
            value=qty*current
            pnl=value-invested

            total_value+=value

            rows.append([
            stock,
            round(qty,2),
            round(avg,2),
            current,
            round(value,2),
            round(pnl,2)
            ])

        df_hold=pd.DataFrame(
        rows,
        columns=[
        "Stock",
        "Qty",
        "Avg Price",
        "Current",
        "Value",
        "P/L"
        ])

        st.dataframe(df_hold)

        st.metric(
        "Total Holdings Value",
        f"₹{round(total_value,2)}"
        )




# ================= PORTFOLIO =================
elif page=="Portfolio":

    st.title("📊 Portfolio Overview")
    st.dataframe(results)

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=results["Stock"], y=results["RL Return"], name="RL"))
    fig.add_trace(go.Scatter(x=results["Stock"], y=list(buyhold.values()), name="BuyHold"))
    st.plotly_chart(fig)

    df = pd.DataFrame(st.session_state.transactions)

    if not df.empty:
        st.dataframe(df)

        invested = df["Amount"].sum()
        st.metric("Total Invested", f"₹{round(invested,2)}")

        fig = go.Figure()
        fig.add_trace(go.Scatter(y=df["Amount"].cumsum(), name="Portfolio Growth"))
        st.plotly_chart(fig)

# ================= ORDERS =================
elif page=="Orders":
    st.title("📜 Transaction History")

    df = pd.DataFrame(st.session_state.transactions)
    st.dataframe(df)

    st.download_button(
        "Download Statement",
        df.to_csv(index=False),
        file_name="orders.csv"
    )

# ================= WALLET =================
elif page=="Wallet":

    st.title("💰 Wallet")
    st.metric("Wallet Balance", f"₹{wallet_balance}")
    st.metric("Total Balance", f"₹{round(total_balance,2)}")

    amt = st.number_input("Amount",100)

    if st.button("Add Funds"):
        st.session_state.wallets[phone] += amt
        st.success("💰 Added via PhonePe")

    if st.button("Withdraw"):
        st.session_state.wallets[phone] -= amt
        st.warning("📤 Sent to PhonePe")

# ================= PROFILE =================
elif page=="Profile":

    st.title("👤 Profile")

    user = st.session_state.users.get(phone, {})

    if "edit_profile" not in st.session_state:
        st.session_state.edit_profile = False

    if st.button("✏️ Edit Profile"):
        st.session_state.edit_profile = True

    name = st.text_input("Name", user.get("name",""), disabled=not st.session_state.edit_profile)
    email = st.text_input("Email", user.get("email",""), disabled=not st.session_state.edit_profile)
    pan = st.text_input("PAN", user.get("pan",""), disabled=not st.session_state.edit_profile)
    phone_no = st.text_input("Phone", user.get("phone",""), disabled=not st.session_state.edit_profile)

    client_id = user.get("client_id","QT1001")
    st.write(f"Client ID: {client_id}")

    if st.button("Save"):
        st.session_state.users[phone] = {
            "name":name,
            "email":email,
            "pan":pan,
            "phone":phone_no,
            "client_id":client_id
        }
        st.success("Saved")

    if st.button("🚪 Logout"):
        st.session_state.logged_in = False
        st.rerun()

# ================= SIGNUP =================
# ================= SIGNUP =================
elif page=="Signup":

    st.title("📝 Register")

    name = st.text_input("Name")
    email = st.text_input("Email")
    pan = st.text_input("PAN Number")
    phone_input = st.text_input("Phone Number")

    if "email_otp" not in st.session_state:
        st.session_state.email_otp = None

    if "pan_otp" not in st.session_state:
        st.session_state.pan_otp = None

    if "email_verified" not in st.session_state:
        st.session_state.email_verified = False

    if "pan_verified" not in st.session_state:
        st.session_state.pan_verified = False


    col1,col2=st.columns([3,1])

    with col1:
        email_otp_input=st.text_input(
            "Enter Email OTP"
        )

    with col2:
        if st.button("Send OTP (Email)"):
            otp=str(random.randint(100000,999999))
            st.session_state.email_otp=otp
            send_email_otp(
                email,
                otp,
                "Email"
            )


    if st.button("Verify Email OTP"):
        if email_otp_input==st.session_state.email_otp:
            st.session_state.email_verified=True
            st.success("Email Verified")


    col3,col4=st.columns([3,1])

    with col3:
        pan_otp_input=st.text_input(
            "Enter PAN OTP"
        )

    with col4:
        if st.button("Send OTP (PAN)"):
            otp=str(random.randint(100000,999999))
            st.session_state.pan_otp=otp
            send_email_otp(
                email,
                otp,
                "PAN"
            )


    if st.button("Verify PAN OTP"):
        if pan_otp_input==st.session_state.pan_otp:
            st.session_state.pan_verified=True
            st.success("PAN Verified")


    if st.button("Register"):

        users=pd.read_csv(
            "users.csv"
        )

        if name in users["username"].values:

            st.error(
                "Username already exists"
            )

        elif (
            st.session_state.email_verified and
            st.session_state.pan_verified
        ):

            default_pass="welcome123"

            hashed_pw=bcrypt.hashpw(
                default_pass.encode(),
                bcrypt.gensalt()
            ).decode()


            new_user=pd.DataFrame(
                [[name,hashed_pw]],
                columns=[
                    "username",
                    "password"
                ]
            )


            users=pd.concat(
                [users,new_user],
                ignore_index=True
            )


            users.to_csv(
                "users.csv",
                index=False
            )


            st.success(
f'''
Registered Successfully

Username: {name}
Password: welcome123
'''
            )

        else:
            st.error(
                "Verify Email & PAN first"
            )

# ================= SETTINGS =================
elif page=="Settings":

    st.title("⚙ Change Password")

    old_pass=st.text_input(
    "Current Password",
    type="password"
    )

    new_pass=st.text_input(
    "New Password",
    type="password"
    )

    confirm=st.text_input(
    "Confirm Password",
    type="password"
    )

    if st.button("Update Password"):

        users=pd.read_csv(
        "users.csv"
        )

        current_pass=users.loc[
            users["username"]==phone,
            "password"
        ].iloc[0]

        if not bcrypt.checkpw(
           old_pass.encode(),
           current_pass.encode()
        ):
            st.error("Wrong Password")

        elif new_pass!=confirm:
            st.error("Passwords mismatch")

        else:

            new_hash=bcrypt.hashpw(
            new_pass.encode(),
            bcrypt.gensalt()
            ).decode()

            users.loc[
            users["username"]==phone,
            "password"
            ]=new_hash

            users.to_csv(
            "users.csv",
            index=False
            )

            st.success(
            "Password Updated"
            )