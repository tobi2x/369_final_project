import streamlit as st
import pandas as pd
import requests
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta

# Page config
st.set_page_config(
    page_title="Excelsior Budget Tracker",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: 700;
        background: linear-gradient(120deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 10px;
        color: white;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    .expense-card {
        background: #f8f9fa;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #667eea;
        margin: 0.5rem 0;
    }
    .stButton>button {
        background: linear-gradient(120deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.5rem 2rem;
        font-weight: 600;
        transition: all 0.3s;
    }
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(102,126,234,0.4);
    }
    .success-message {
        background: #d4edda;
        color: #155724;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #28a745;
    }
</style>
""", unsafe_allow_html=True)

BASE_URL = "http://excelsior_api:8000"

class APIClient:
    def __init__(self):
        self.token = None

    def set_token(self, token: str):
        self.token = token

    def _headers(self):
        if self.token:
            return {"Authorization": f"Bearer {self.token}"}
        return {}

    def signup(self, email: str, password: str):
        res = requests.post(f"{BASE_URL}/auth/signup", json={"email": email, "password": password})
        res.raise_for_status()
        data = res.json()
        self.set_token(data["access_token"])
        return data

    def login(self, email: str, password: str):
        res = requests.post(f"{BASE_URL}/auth/login", json={"email": email, "password": password})
        res.raise_for_status()
        data = res.json()
        self.set_token(data["access_token"])
        return data

    def get_expenses(self, from_date=None, to_date=None):
        params = {}
        if from_date:
            params['from_date'] = from_date.isoformat()
        if to_date:
            params['to_date'] = to_date.isoformat()
        res = requests.get(f"{BASE_URL}/expenses", headers=self._headers(), params=params)
        res.raise_for_status()
        return res.json()

    def add_expense_nl(self, text: str):
        res = requests.post(f"{BASE_URL}/expenses/nl", headers=self._headers(), json={"text": text})
        res.raise_for_status()
        return res.json()

    def get_summary(self, from_date=None, to_date=None):
        params = {}
        if from_date:
            params['from_date'] = from_date.isoformat()
        if to_date:
            params['to_date'] = to_date.isoformat()
        res = requests.get(f"{BASE_URL}/expenses/summary", headers=self._headers(), params=params)
        res.raise_for_status()
        return res.json()
    
    def get_categories(self):
        res = requests.get(f"{BASE_URL}/expenses/categories", headers=self._headers())
        res.raise_for_status()
        return res.json()
    
    def get_monthly(self):
        res = requests.get(f"{BASE_URL}/expenses/monthly", headers=self._headers())
        res.raise_for_status()
        return res.json()
    
    def get_inputs(self):
        res = requests.get(f"{BASE_URL}/expenses/inputs", headers=self._headers())
        res.raise_for_status()
        return res.json()
    
    def update_expense(self, expense_id: str, data: dict):
        res = requests.patch(f"{BASE_URL}/expenses/{expense_id}", headers=self._headers(), json=data)
        res.raise_for_status()
        return res.json()
    
    def delete_expense(self, expense_id: str):
        res = requests.delete(f"{BASE_URL}/expenses/{expense_id}", headers=self._headers())
        res.raise_for_status()
        return res.json()
    
    def get_expense(self, expense_id: str):
        res = requests.get(f"{BASE_URL}/expenses/{expense_id}", headers=self._headers())
        res.raise_for_status()
        return res.json()

# Initialize API client
if "api_client" not in st.session_state:
    st.session_state.api_client = APIClient()

client = st.session_state.api_client

# Restore token if previously logged in
if "token" in st.session_state:
    client.set_token(st.session_state.token)

# Initialize session state
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

# ==================== LOGIN PAGE ====================
if not st.session_state.logged_in:
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown('<h1 class="main-header">💰 Excelsior</h1>', unsafe_allow_html=True)
        st.markdown('<p style="text-align: center; color: #6c757d; font-size: 1.2rem;">AI-Powered Budget Tracking</p>', unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        tab1, tab2 = st.tabs(["🔐 Login", "📝 Sign Up"])
        
        with tab1:
            with st.form("login_form"):
                email = st.text_input("Email", placeholder="your.email@example.com")
                password = st.text_input("Password", type="password", placeholder="••••••••")
                submit = st.form_submit_button("Login", use_container_width=True)
                
                if submit:
                    if not email or not password:
                        st.error("Please fill in all fields")
                    else:
                        with st.spinner("Logging in..."):
                            try:
                                client.login(email, password)
                                st.session_state.token = client.token
                                st.session_state.logged_in = True
                                st.session_state.user_email = email
                                st.rerun()
                            except Exception as e:
                                st.error(f"❌ Login failed: {str(e)}")
        
        with tab2:
            with st.form("signup_form"):
                email_s = st.text_input("Email", placeholder="your.email@example.com", key="signup_email")
                password_s = st.text_input("Password", type="password", placeholder="••••••••", key="signup_password")
                password_confirm = st.text_input("Confirm Password", type="password", placeholder="••••••••")
                submit_s = st.form_submit_button("Create Account", use_container_width=True)
                
                if submit_s:
                    if not email_s or not password_s or not password_confirm:
                        st.error("Please fill in all fields")
                    elif password_s != password_confirm:
                        st.error("Passwords don't match")
                    else:
                        with st.spinner("Creating account..."):
                            try:
                                client.signup(email_s, password_s)
                                st.session_state.token = client.token
                                st.session_state.logged_in = True
                                st.session_state.user_email = email_s
                                st.rerun()
                            except Exception as e:
                                st.error(f"❌ Signup failed: {str(e)}")

# ==================== MAIN APP ====================
else:
    # Sidebar
    with st.sidebar:
        st.markdown("### 👤 Account")
        st.write(f"**{st.session_state.get('user_email', 'User')}**")
        
        if st.button("🚪 Logout", use_container_width=True):
            st.session_state.logged_in = False
            st.session_state.token = None
            st.session_state.user_email = None
            st.rerun()
        
        st.markdown("---")
        st.markdown("### 📅 Date Range")
        date_filter = st.radio("Filter by:", ["Last 4 weeks", "Last month", "Last 3 months", "All time", "Custom"])
        
        if date_filter == "Custom":
            from_date = st.date_input("From")
            to_date = st.date_input("To")
        else:
            to_date = datetime.now()
            if date_filter == "Last 4 weeks":
                from_date = to_date - timedelta(weeks=4)
            elif date_filter == "Last month":
                from_date = to_date - timedelta(days=30)
            elif date_filter == "Last 3 months":
                from_date = to_date - timedelta(days=90)
            else:
                from_date = None
        
        st.markdown("---")
        st.markdown("### 🧭 Navigation")
        page = st.radio("Go to:", ["📊 Dashboard", "➕ Add Expense", "📝 All Expenses", "📈 Trends", "🔍 Input History"])
    
    # Header
    st.markdown('<h1 class="main-header">💰 Excelsior Budget Tracker</h1>', unsafe_allow_html=True)
    
    # ==================== DASHBOARD PAGE ====================
    if page == "📊 Dashboard":
        try:
            with st.spinner("Loading dashboard..."):
                summary = client.get_summary(from_date, to_date if date_filter != "All time" else None)
                expenses = client.get_expenses(from_date, to_date if date_filter != "All time" else None)
            
            # Key Metrics
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.markdown(f"""
                <div class="metric-card">
                    <h3 style="margin:0; font-size:1rem; opacity:0.9;">💵 Total Spent</h3>
                    <h2 style="margin:0.5rem 0 0 0; font-size:2rem;">${summary['total_spent']/100:.2f}</h2>
                </div>
                """, unsafe_allow_html=True)
            
            with col2:
                st.markdown(f"""
                <div class="metric-card">
                    <h3 style="margin:0; font-size:1rem; opacity:0.9;">🧾 Transactions</h3>
                    <h2 style="margin:0.5rem 0 0 0; font-size:2rem;">{summary['count']}</h2>
                </div>
                """, unsafe_allow_html=True)
            
            with col3:
                avg = summary['total_spent'] / summary['count'] if summary['count'] > 0 else 0
                st.markdown(f"""
                <div class="metric-card">
                    <h3 style="margin:0; font-size:1rem; opacity:0.9;">📊 Avg/Transaction</h3>
                    <h2 style="margin:0.5rem 0 0 0; font-size:2rem;">${avg/100:.2f}</h2>
                </div>
                """, unsafe_allow_html=True)
            
            with col4:
                categories = len(summary['by_category'])
                st.markdown(f"""
                <div class="metric-card">
                    <h3 style="margin:0; font-size:1rem; opacity:0.9;">🏷️ Categories</h3>
                    <h2 style="margin:0.5rem 0 0 0; font-size:2rem;">{categories}</h2>
                </div>
                """, unsafe_allow_html=True)
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            # Charts Row
            if summary['by_category']:
                col1, col2 = st.columns(2)
                
                with col1:
                    st.subheader("📊 Spending by Category")
                    cat_data = pd.DataFrame([
                        {"Category": k, "Amount": v/100} 
                        for k, v in summary['by_category'].items()
                    ])
                    fig = px.pie(cat_data, values='Amount', names='Category', 
                                color_discrete_sequence=px.colors.sequential.Purples_r,
                                hole=0.4)
                    fig.update_traces(textposition='inside', textinfo='percent+label')
                    fig.update_layout(showlegend=False, height=400)
                    st.plotly_chart(fig, use_container_width=True)
                
                with col2:
                    st.subheader("💰 Category Breakdown")
                    cat_data_sorted = cat_data.sort_values('Amount', ascending=False)
                    fig = px.bar(cat_data_sorted, x='Amount', y='Category', 
                                orientation='h',
                                color='Amount',
                                color_continuous_scale='Purples')
                    fig.update_layout(showlegend=False, height=400, xaxis_title="Amount ($)", yaxis_title="")
                    st.plotly_chart(fig, use_container_width=True)
            
            # Recent Expenses
            st.subheader("🕐 Recent Expenses")
            if expenses:
                df = pd.DataFrame(expenses)
                df['amount'] = df['amount_cents'] / 100
                df['date'] = pd.to_datetime(df['expense_date']).dt.strftime('%Y-%m-%d %H:%M')
                
                for _, row in df.head(5).iterrows():
                    col1, col2, col3, col4 = st.columns([3, 2, 2, 2])
                    with col1:
                        st.write(f"**{row['description']}**")
                    with col2:
                        st.write(f"🏷️ {row['category']}")
                    with col3:
                        st.write(f"💵 ${row['amount']:.2f}")
                    with col4:
                        st.write(f"📅 {row['date']}")
                    st.markdown("---")
            else:
                st.info("No expenses yet. Add your first expense!")
        
        except Exception as e:
            st.error(f"❌ Error loading dashboard: {e}")
    
    # ==================== ADD EXPENSE PAGE ====================
    elif page == "➕ Add Expense":
        st.subheader("✨ Add New Expense (AI-Powered)")
        st.markdown("Just type naturally! The AI understands phrases like:")
        st.markdown("- *'Bought groceries for $45 and paid $15 for Uber'*")
        st.markdown("- *'Spent $120 at Target, Spent $30 at Starbucks'*")
        st.markdown("- *'Dinner was $85, parking $10'*")
        
        with st.form("add_expense_form"):
            expense_text = st.text_area(
                "What did you spend?",
                placeholder="e.g., Bought coffee for $5.50 and lunch for $12",
                height=100
            )
            submitted = st.form_submit_button("🚀 Parse & Add Expense", use_container_width=True)
            
            if submitted:
                if not expense_text.strip():
                    st.warning("Please enter some expense details")
                else:
                    with st.spinner("🤖 AI is parsing your expenses..."):
                        try:
                            res = client.add_expense_nl(expense_text)
                            st.success(f"✅ Successfully added {len(res['items'])} expense(s)!")
                            
                            # Show what was added
                            st.markdown("#### Added Expenses:")
                            for item in res['items']:
                                st.markdown(f"""
                                <div class="expense-card">
                                    <strong>{item['description']}</strong> - ${item['amount_cents']/100:.2f}
                                    <br><small>Category: {item['category']} | Merchant: {item.get('merchant', 'N/A')}</small>
                                </div>
                                """, unsafe_allow_html=True)
                            
                            st.balloons()
                        except Exception as e:
                            st.error(f"❌ Failed to add expense: {e}")
    
    # ==================== ALL EXPENSES PAGE ====================
    elif page == "📝 All Expenses":
        st.subheader("📝 All Your Expenses")
        
        try:
            expenses = client.get_expenses(from_date, to_date if date_filter != "All time" else None)
            
            if expenses:
                df = pd.DataFrame(expenses)
                df['amount'] = df['amount_cents'] / 100
                df['date'] = pd.to_datetime(df['expense_date']).dt.strftime('%Y-%m-%d')
                
                # Category filter
                categories = df['category'].unique().tolist()
                selected_category = st.selectbox("Filter by category:", ["All"] + categories)
                
                if selected_category != "All":
                    df = df[df['category'] == selected_category]
                
                # Display expenses with edit/delete
                st.markdown(f"**Showing {len(df)} expenses**")
                
                for idx, row in df.iterrows():
                    with st.expander(f"💵 ${row['amount']:.2f} - {row['description']} ({row['date']})"):
                        col1, col2 = st.columns([3, 1])
                        
                        with col1:
                            st.write(f"**Category:** {row['category']}")
                            st.write(f"**Merchant:** {row.get('merchant', 'N/A')}")
                            st.write(f"**Date:** {row['date']}")
                            st.write(f"**Amount:** ${row['amount']:.2f}")
                        
                        with col2:
                            if st.button("🗑️ Delete", key=f"del_{row['id']}"):
                                try:
                                    client.delete_expense(str(row['id']))
                                    st.success("Deleted!")
                                    st.rerun()
                                except Exception as e:
                                    st.error(f"Error: {e}")
                            
                            if st.button("✏️ Edit", key=f"edit_{row['id']}"):
                                st.session_state[f"editing_{row['id']}"] = True
                        
                        # Edit form
                        if st.session_state.get(f"editing_{row['id']}", False):
                            with st.form(f"edit_form_{row['id']}"):
                                new_desc = st.text_input("Description", value=row['description'])
                                new_amount = st.number_input("Amount ($)", value=row['amount'], step=0.01)
                                new_category = st.selectbox("Category", 
                                    ["groceries", "transport", "food", "entertainment", "utilities", "other"],
                                    index=["groceries", "transport", "food", "entertainment", "utilities", "other"].index(row['category']))
                                new_merchant = st.text_input("Merchant", value=row.get('merchant', ''))
                                
                                col1, col2 = st.columns(2)
                                with col1:
                                    if st.form_submit_button("💾 Save"):
                                        try:
                                            client.update_expense(str(row['id']), {
                                                "description": new_desc,
                                                "amount_cents": int(new_amount * 100),
                                                "category": new_category,
                                                "merchant": new_merchant if new_merchant else None
                                            })
                                            st.success("Updated!")
                                            st.session_state[f"editing_{row['id']}"] = False
                                            st.rerun()
                                        except Exception as e:
                                            st.error(f"Error: {e}")
                                with col2:
                                    if st.form_submit_button("❌ Cancel"):
                                        st.session_state[f"editing_{row['id']}"] = False
                                        st.rerun()
                
                # Export option
                st.markdown("---")
                csv = df.to_csv(index=False)
                st.download_button(
                    label="📥 Download as CSV",
                    data=csv,
                    file_name=f"expenses_{datetime.now().strftime('%Y%m%d')}.csv",
                    mime="text/csv"
                )
            else:
                st.info("No expenses found for this period")
        
        except Exception as e:
            st.error(f"❌ Error loading expenses: {e}")
    
    # ==================== TRENDS PAGE ====================
    elif page == "📈 Trends":
        st.subheader("📈 Spending Trends")
        
        try:
            monthly = client.get_monthly()
            
            if monthly:
                # Prepare data
                df = pd.DataFrame([
                    {"Month": k, "Amount": v/100} 
                    for k, v in monthly.items()
                ])
                df = df.sort_values('Month')
                
                # Line chart
                fig = go.Figure()
                fig.add_trace(go.Scatter(
                    x=df['Month'], 
                    y=df['Amount'],
                    mode='lines+markers',
                    line=dict(color='#667eea', width=3),
                    marker=dict(size=10, color='#764ba2'),
                    fill='tozeroy',
                    fillcolor='rgba(102, 126, 234, 0.2)'
                ))
                fig.update_layout(
                    title="Monthly Spending Over Time",
                    xaxis_title="Month",
                    yaxis_title="Amount ($)",
                    height=400,
                    hovermode='x'
                )
                st.plotly_chart(fig, use_container_width=True)
                
                # Stats
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("📊 Average/Month", f"${df['Amount'].mean():.2f}")
                with col2:
                    st.metric("📈 Highest Month", f"${df['Amount'].max():.2f}")
                with col3:
                    st.metric("📉 Lowest Month", f"${df['Amount'].min():.2f}")
                
                # Month-over-month change
                if len(df) >= 2:
                    st.markdown("---")
                    st.subheader("📊 Month-over-Month Change")
                    df['Change'] = df['Amount'].diff()
                    df['Change_Pct'] = df['Amount'].pct_change() * 100
                    
                    for _, row in df.iloc[1:].iterrows():
                        change = row['Change']
                        change_pct = row['Change_Pct']
                        emoji = "📈" if change > 0 else "📉"
                        color = "red" if change > 0 else "green"
                        st.markdown(f"**{row['Month']}**: {emoji} ${abs(change):.2f} ({abs(change_pct):.1f}%) <span style='color:{color}'>{'increase' if change > 0 else 'decrease'}</span>", unsafe_allow_html=True)
            else:
                st.info("Not enough data for trends. Add more expenses!")
        
        except Exception as e:
            st.error(f"❌ Error loading trends: {e}")
    
    # ==================== INPUT HISTORY PAGE ====================
    elif page == "🔍 Input History":
        st.subheader("🔍 AI Parsing History")
        st.markdown("See what you typed vs. what our AI understood")
        
        try:
            inputs = client.get_inputs()
            
            if inputs:
                for inp in inputs[:10]:  # Show last 10
                    status = "✅" if inp['parsed_ok'] else "❌"
                    with st.expander(f"{status} {inp['raw_text'][:50]}... ({inp['created_at'][:10]})"):
                        st.markdown(f"**Original Input:**")
                        st.code(inp['raw_text'])
                        
                        if inp['parsed_ok']:
                            st.markdown("**AI Response:**")
                            st.json(inp['llm_response'])
                        else:
                            st.error("Parsing failed")
                            if inp['llm_response']:
                                st.json(inp['llm_response'])
            else:
                st.info("No input history yet")
        
        except Exception as e:
            st.error(f"❌ Error loading history: {e}")