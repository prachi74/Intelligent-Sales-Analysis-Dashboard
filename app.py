import streamlit as st
import pandas as pd
import hashlib
import os
import plotly.express as px

USER_FILE = "users.csv"

# ---------------- STYLE ---------------- #
st.markdown("""
<style>
[data-testid="stAppViewContainer"] {
    background: linear-gradient(135deg, #0f172a, #1e3a8a);
}

[data-testid="stSidebar"] {
    background-color: rgba(0,0,0,0.5);
}
</style>
""", unsafe_allow_html=True)
# ---------------- PASSWORD ---------------- #
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# ---------------- USERS ---------------- #
def load_users():
    if os.path.exists(USER_FILE):
        return pd.read_csv(USER_FILE)
    return pd.DataFrame(columns=["username","email","password","role"])

def save_user(username, email, password):
    df = load_users()
    if email in df['email'].values:
        return False
    password = hash_password(password)
    new = pd.DataFrame([[username,email,password,"user"]], columns=df.columns)
    df = pd.concat([df,new], ignore_index=True)
    df.to_csv(USER_FILE,index=False)
    return True

def check_login(email, password):
    df = load_users()
    password = hash_password(password)
    return df[(df['email']==email) & (df['password']==password)]

def reset_password(email, new_password):
    df = load_users()
    if email not in df['email'].values:
        return False
    df.loc[df['email']==email,'password'] = hash_password(new_password)
    df.to_csv(USER_FILE,index=False)
    return True

# ---------------- SESSION ---------------- #
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "page" not in st.session_state:
    st.session_state.page = "login"

# ---------------- AUTH UI ---------------- #
if not st.session_state.logged_in:

    col1,col2,col3 = st.columns([1,2,1])

    with col2:

        if st.session_state.page == "login":
            st.title("🔐 Login")

            email = st.text_input("Email")
            password = st.text_input("Password", type="password")

            if st.button("Login"):
                user = check_login(email,password)
                if not user.empty:
                    st.session_state.logged_in = True
                    st.session_state.username = user.iloc[0]['username']
                    st.rerun()
                else:
                    st.error("Invalid credentials")

            if st.button("Signup"):
                st.session_state.page = "signup"
                st.rerun()

            if st.button("Forgot Password"):
                st.session_state.page = "forgot"
                st.rerun()

        elif st.session_state.page == "signup":
            st.title("📝 Signup")

            username = st.text_input("Username")
            email = st.text_input("Email")
            password = st.text_input("Password", type="password")

            if st.button("Create Account"):
                if save_user(username,email,password):
                    st.success("Account created!")
                    st.session_state.page = "login"
                    st.rerun()
                else:
                    st.error("Email already exists")

            if st.button("Back"):
                st.session_state.page = "login"
                st.rerun()

        elif st.session_state.page == "forgot":
            st.title("🔑 Reset Password")

            email = st.text_input("Email")
            new_pass = st.text_input("New Password", type="password")

            if st.button("Reset"):
                if reset_password(email,new_pass):
                    st.success("Password updated!")
                    st.session_state.page = "login"
                    st.rerun()
                else:
                    st.error("Email not found")

            if st.button("Back"):
                st.session_state.page = "login"
                st.rerun()

# ---------------- DASHBOARD ---------------- #

else:
    # ---------------- HERO HEADER ---------------- #
    st.image("logo.png", use_container_width=True)


    st.markdown("<br>", unsafe_allow_html=True)
    # ---------------- HEADER ---------------- #
    col1, col2 = st.columns([1, 4])

    with col1:
        st.image("logo.png", width=90)

    with col2:
        st.markdown(f"""
        <h2 style='margin-bottom:0; color:#1f77ff;'>
            Intelligent Sales Dashboard
        </h2>
        <p style='margin-top:0; color:gray;'>
            Analyze trends • Track performance • Make smarter decisions
        </p>
        <p style='font-size:14px; color:#9ca3af;'>
            👤 Welcome, {st.session_state.username}
        </p>
        """, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown(f"""
    <h1 style='text-align:center;'>🚀 Sales Analytics Dashboard</h1>
    <p style='text-align:center;'>Welcome {st.session_state.username}</p>
    """, unsafe_allow_html=True)

    # ---------------- LOAD DATA ---------------- #
    df = pd.read_csv("Supermart Grocery Sales - Retail Analytics Dataset (1).csv")

    df.columns = df.columns.str.strip()
    df.drop_duplicates(inplace=True)
    df['Order Date'] = pd.to_datetime(df['Order Date'], errors='coerce')
    df.dropna(subset=['Order Date'], inplace=True)
    df = df[df['Sales'] > 0]

    df['Region'] = df['Region'].str.strip().str.title()
    df['Category'] = df['Category'].str.strip().str.title()
    df['Sub Category'] = df['Sub Category'].str.strip().str.title()

    df['Month'] = df['Order Date'].dt.to_period('M').astype(str)

    # ---------------- FILTERS ---------------- #
    st.sidebar.header("🔍 Filters")

    region = st.sidebar.multiselect("Region", df['Region'].unique())
    category = st.sidebar.multiselect("Category", df['Category'].unique())

    filtered_df = df.copy()

    if region:
        filtered_df = filtered_df[filtered_df['Region'].isin(region)]

    if category:
        filtered_df = filtered_df[filtered_df['Category'].isin(category)]

    # ---------------- KPIs ---------------- #
    st.markdown("## 📌 Key Metrics")

    total_sales = filtered_df['Sales'].sum()
    total_profit = filtered_df['Profit'].sum()
    profit_margin = (total_profit / total_sales) * 100 if total_sales != 0 else 0
    avg_discount = filtered_df['Discount'].mean()

    col1, col2, col3, col4 = st.columns(4, gap="large")

    col1.metric("💰 Sales", int(total_sales))
    col2.metric("📈 Profit", int(total_profit))
    col3.metric("📊 Margin %", round(profit_margin, 2))
    col4.metric("🏷 Discount", round(avg_discount, 2))

    st.markdown("---")

    # ---------------- TABS ---------------- #
    tab1, tab2, tab3 = st.tabs(["📈 Trends", "📊 Category", "🌍 Region"])

    # ---------------- TAB 1 ---------------- #
    with tab1:
        st.subheader("📈 Monthly Sales by Category")

        monthly = filtered_df.groupby(['Month','Category'])['Sales'].sum().reset_index()

        fig = px.line(
            monthly,
            x='Month',
            y='Sales',
            color='Category',
            markers=True,
            color_discrete_sequence=px.colors.qualitative.Set2
        )
        st.plotly_chart(fig, use_container_width=True)

        st.subheader("📉 Sales vs Profit")

        fig2 = px.scatter(
            filtered_df,
            x='Sales',
            y='Profit',
            color='Category',
            size='Sales'
        )
        st.plotly_chart(fig2, use_container_width=True)

    # ---------------- TAB 2 ---------------- #
    with tab2:
        st.subheader("🥧 Sales Distribution")

        fig = px.pie(
            filtered_df,
            names='Category',
            values='Sales',
            hole=0.4
        )
        st.plotly_chart(fig, use_container_width=True)

        st.subheader("🏆 Top Sub-Categories")

        top = filtered_df.groupby('Sub Category')['Sales'].sum().reset_index()

        fig2 = px.bar(
            top.sort_values(by='Sales', ascending=False).head(5),
            x='Sub Category',
            y='Sales',
            color='Sales',
            color_continuous_scale='Blues'
        )
        st.plotly_chart(fig2, use_container_width=True)

    # ---------------- TAB 3 ---------------- #
    with tab3:
        st.subheader("🌍 Category vs Region")

        grouped = filtered_df.groupby(['Region','Category'])['Sales'].sum().reset_index()

        fig = px.bar(
            grouped,
            x='Region',
            y='Sales',
            color='Category',
            barmode='group'
        )
        st.plotly_chart(fig, use_container_width=True)

    # ---------------- INSIGHTS ---------------- #
    st.markdown("---")
    st.markdown("## 🧠 Key Insights")

    st.write(f"""
    - 🏆 Top Category: **{filtered_df.groupby('Category')['Sales'].sum().idxmax()}**
    - 🌍 Best Region: **{filtered_df.groupby('Region')['Profit'].sum().idxmax()}**
    - 💰 Total Profit: **{int(total_profit)}**
    """)

    # ---------------- LOGOUT ---------------- #
    if st.button("Logout"):
        st.session_state.logged_in = False
        st.rerun()