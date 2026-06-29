import streamlit as st
import os
import pandas as pd
import plotly.express as px
from datetime import datetime

# Import database operations
import database as db

# Import modules
from modules.chat import run_chat_module
from modules.summarizer import run_summarizer_module
from modules.sentiment import run_sentiment_module
from modules.classifier import run_classifier_module
from modules.resume import run_resume_module
from modules.content_gen import run_content_gen_module

# 1. Page Configuration
st.set_page_config(
    page_title="AI Multi-Tool Platform",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 2. Inject Custom CSS
def load_css(file_path):
    if os.path.exists(file_path):
        with open(file_path, "r", encoding="utf-8") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

load_css("assets/style.css")

# 3. Session State Initialization
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False
if "username" not in st.session_state:
    st.session_state.username = None
if "current_page" not in st.session_state:
    st.session_state.current_page = "📊 Dashboard"

# 4. Authentication Flow (Login / Register)
def render_auth_page():
    st.markdown("<h1 class='gradient-header' style='text-align:center;'>⚡ AI Multi-Tool Platform</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align:center; color:#94a3b8; font-size:1.1rem; margin-bottom:2rem;'>A premium suite of deep learning and local NLP modules for intelligence operations.</p>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 1.5, 1])
    
    with col2:
        st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
        tab1, tab2 = st.tabs(["🔒 User Login", "📝 Register Account"])
        
        with tab1:
            login_username = st.text_input("Username:", key="login_username").strip().lower()
            login_password = st.text_input("Password:", type="password", key="login_password")
            
            if st.button("Sign In"):
                if not login_username or not login_password:
                    st.error("⚠️ Username and password cannot be empty.")
                else:
                    user_profile = db.authenticate_user(login_username, login_password)
                    if user_profile:
                        st.session_state.authenticated = True
                        st.session_state.username = user_profile["username"]
                        st.session_state.user_data = user_profile
                        st.success("🎉 Welcome back! Loading your dashboard...")
                        db.log_activity(user_profile["username"], "Auth", "login", "Success")
                        st.rerun()
                    else:
                        st.error("❌ Invalid username or password.")
                        
        with tab2:
            reg_fullname = st.text_input("Full Name:", key="reg_fullname")
            reg_email = st.text_input("Email Address:", key="reg_email")
            reg_username = st.text_input("Username:", key="reg_username").strip().lower()
            reg_password = st.text_input("Password:", type="password", key="reg_password")
            reg_confirm = st.text_input("Confirm Password:", type="password", key="reg_confirm")
            
            if st.button("Register Account"):
                if not all([reg_fullname, reg_email, reg_username, reg_password, reg_confirm]):
                    st.error("⚠️ All fields are required.")
                elif reg_password != reg_confirm:
                    st.error("❌ Passwords do not match.")
                elif len(reg_password) < 6:
                    st.error("❌ Password must be at least 6 characters.")
                else:
                    success = db.register_user(reg_username, reg_email, reg_password, reg_fullname)
                    if success:
                        st.success("🎉 Registration successful! You can now log in.")
                        db.log_activity(reg_username, "Auth", "register", "Success")
                    else:
                        st.error("❌ Username already exists. Please choose another one.")
                        
        st.markdown("</div>", unsafe_allow_html=True)

# 5. Render Core Dashboard
def render_dashboard(username: str):
    profile = db.get_user_profile(username)
    stats = db.get_user_usage_stats(username)
    global_stats = db.get_system_analytics()
    
    st.markdown(f"<h1 class='gradient-header'>🚀 Welcome back, {profile['full_name']}!</h1>", unsafe_allow_html=True)
    st.markdown("<p style='color:#94a3b8; font-size:1.1rem; margin-bottom:20px;'>Here is your analytical tool performance and usage statistics.</p>", unsafe_allow_html=True)
    
    # User stats cards
    # Calculate account age
    try:
        created_date = datetime.strptime(profile['created_at'], '%Y-%m-%d %H:%M:%S')
        age_days = (datetime.now() - created_date).days
        if age_days < 1:
            age_days = 1
    except Exception:
        age_days = 1
        
    st.markdown(
        f"<div class='stats-grid'>"
        f"<div class='stat-card'>"
        f"<div class='stat-label'>Personal Queries</div>"
        f"<div class='stat-value'>{stats['total_operations']}</div>"
        f"</div>"
        f"<div class='stat-card'>"
        f"<div class='stat-label'>Favorite Module</div>"
        f"<div class='stat-value' style='font-size:1.5rem; padding-top:6px; color:#c084fc;'>{stats['favorite_module']}</div>"
        f"</div>"
        f"<div class='stat-card'>"
        f"<div class='stat-label'>Platform Members</div>"
        f"<div class='stat-value'>{global_stats['total_users']}</div>"
        f"</div>"
        f"<div class='stat-card'>"
        f"<div class='stat-label'>Account Age</div>"
        f"<div class='stat-value'>{age_days} Day(s)</div>"
        f"</div>"
        f"</div>",
        unsafe_allow_html=True
    )
    
    col1, col2 = st.columns([1.2, 1])
    
    with col1:
        st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
        st.markdown("### 📊 Module Usage Analytics")
        
        if stats['module_usage']:
            df_usage = pd.DataFrame(list(stats['module_usage'].items()), columns=["Module", "Usage Count"])
            fig_usage = px.bar(df_usage, x="Usage Count", y="Module", orientation="h",
                               color="Module", color_discrete_sequence=px.colors.qualitative.Prism,
                               text_auto=True, height=280)
            fig_usage.update_layout(showlegend=False, margin=dict(l=20, r=20, t=10, b=10),
                                    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                                    font_color="#f3f4f6")
            fig_usage.update_xaxes(gridcolor="rgba(255,255,255,0.05)")
            st.plotly_chart(fig_usage, use_container_width=True)
        else:
            st.info("💡 You have not executed queries in any module yet. Try them out in the sidebar to populate your dashboard charts!")
        st.markdown("</div>", unsafe_allow_html=True)
        
    with col2:
        st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
        st.markdown("### 🕒 Recent Activity Log")
        
        if stats['recent_activity']:
            df_activities = pd.DataFrame(stats['recent_activity'])
            # Format dataframe column titles
            df_activities.columns = ["Module Name", "Action Taken", "Timestamp"]
            st.dataframe(df_activities, use_container_width=True)
        else:
            st.write("No logs recorded yet.")
        st.markdown("</div>", unsafe_allow_html=True)
        
    # Global Activity Trend (Optional Metric graph)
    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    st.markdown("### 📈 Global Operations Trend")
    if global_stats['usage_trends']:
        df_trends = pd.DataFrame(global_stats['usage_trends'])
        df_trends.columns = ["Date", "Queries Ran"]
        fig_trend = px.line(df_trends, x="Date", y="Queries Ran", markers=True, height=220)
        fig_trend.update_traces(line_color="#a855f7", marker=dict(size=8, color="#6366f1"))
        fig_trend.update_layout(margin=dict(l=20, r=20, t=10, b=10),
                                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                                font_color="#f3f4f6")
        fig_trend.update_xaxes(gridcolor="rgba(255,255,255,0.05)")
        fig_trend.update_yaxes(gridcolor="rgba(255,255,255,0.05)")
        st.plotly_chart(fig_trend, use_container_width=True)
    else:
        st.write("Generating system trends on next logs...")
    st.markdown("</div>", unsafe_allow_html=True)

# 6. Profile Settings View
def render_profile_view(username: str):
    profile = db.get_user_profile(username)
    st.markdown("<h2 class='gradient-subheader'>👤 User Profile Settings</h2>", unsafe_allow_html=True)
    st.write("Manage your details and update your credentials.")
    
    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    with col1:
        edit_fullname = st.text_input("Full Name:", value=profile["full_name"])
        edit_email = st.text_input("Email:", value=profile["email"])
    with col2:
        edit_bio = st.text_area("Bio / Headline:", value=profile["bio"], height=100, placeholder="Write a short summary about yourself...")
        
    if st.button("Save Profile Changes"):
        success = db.update_user_profile(username, edit_email, edit_fullname, edit_bio)
        if success:
            st.success("✅ Profile updated successfully!")
            db.log_activity(username, "Profile", "update_profile", "Success")
            st.rerun()
        else:
            st.error("❌ Failed to update profile details.")
            
    st.markdown("</div>", unsafe_allow_html=True)

# 7. Navigation Routing logic
def main():
    if not st.session_state.authenticated:
        render_auth_page()
    else:
        # Fetch current user profile to render sidebar details
        profile = db.get_user_profile(st.session_state.username)
        
        # Sidebar Menu
        with st.sidebar:
            st.markdown(f"<div style='text-align:center; padding:10px 0;'><h2 style='color:#a855f7; margin-bottom:0;'>⚡ Multi-Tool</h2><small style='color:#64748b;'>Platform Dashboard</small></div>", unsafe_allow_html=True)
            st.markdown("---")
            
            # User profile card in sidebar
            st.markdown(
                f"<div style='background:rgba(255,255,255,0.03); border:1px solid rgba(255,255,255,0.05); border-radius:10px; padding:15px; margin-bottom:15px;'>"
                f"<div style='font-weight:600; color:#f3f4f6;'>{profile['full_name']}</div>"
                f"<small style='color:#94a3b8;'>@{profile['username']}</small>"
                f"</div>",
                unsafe_allow_html=True
            )
            
            # Page routing list
            pages = [
                "📊 Dashboard",
                "💬 AI Chat Assistant",
                "📝 Text Summarizer",
                "📊 Sentiment Analysis",
                "🖼️ Image Classification",
                "📄 Resume Analyzer",
                "✍️ AI Content Generator",
                "👤 Profile Settings"
            ]
            
            selected_page = st.radio("Navigate Platform:", pages, index=pages.index(st.session_state.current_page))
            st.session_state.current_page = selected_page
            
            st.markdown("---")
            if st.button("🚪 Logout Account"):
                db.log_activity(st.session_state.username, "Auth", "logout", "Success")
                st.session_state.authenticated = False
                st.session_state.username = None
                st.rerun()
                
        # Main Window Render based on Sidebar Selection
        if st.session_state.current_page == "📊 Dashboard":
            render_dashboard(st.session_state.username)
        elif st.session_state.current_page == "💬 AI Chat Assistant":
            run_chat_module(st.session_state.username)
        elif st.session_state.current_page == "📝 Text Summarizer":
            run_summarizer_module(st.session_state.username)
        elif st.session_state.current_page == "📊 Sentiment Analysis":
            run_sentiment_module(st.session_state.username)
        elif st.session_state.current_page == "🖼️ Image Classification":
            run_classifier_module(st.session_state.username)
        elif st.session_state.current_page == "📄 Resume Analyzer":
            run_resume_module(st.session_state.username)
        elif st.session_state.current_page == "✍️ AI Content Generator":
            run_content_gen_module(st.session_state.username)
        elif st.session_state.current_page == "👤 Profile Settings":
            render_profile_view(st.session_state.username)

if __name__ == "__main__":
    main()
