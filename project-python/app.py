import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import requests
from typing import Optional
import time

# Page configuration
st.set_page_config(
    page_title="Top 100 World Universities",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        color: #1E3A5F;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #5A6C7D;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 12px;
        color: white;
        text-align: center;
    }
    .school-card {
        background: #ffffff;
        padding: 1.5rem;
        border-radius: 12px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        margin-bottom: 1rem;
        border-left: 4px solid #667eea;
    }
    .rank-badge {
        background: #667eea;
        color: white;
        padding: 0.25rem 0.75rem;
        border-radius: 20px;
        font-weight: bold;
        font-size: 0.9rem;
    }
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        padding: 0.5rem 2rem;
        border-radius: 8px;
        font-weight: 600;
    }
    .auth-form {
        background: #f8f9fa;
        padding: 2rem;
        border-radius: 12px;
        max-width: 400px;
        margin: 0 auto;
    }
</style>
""", unsafe_allow_html=True)

# API Base URL
API_URL = "http://localhost:8000/api"

# Session state initialization
if 'authenticated' not in st.session_state:
    st.session_state.authenticated = False
if 'token' not in st.session_state:
    st.session_state.token = None
if 'user' not in st.session_state:
    st.session_state.user = None
if 'favorites' not in st.session_state:
    st.session_state.favorites = []


def api_request(endpoint: str, method: str = "GET", data: dict = None, auth: bool = False) -> Optional[dict]:
    """Make API request with optional authentication"""
    headers = {}
    if auth and st.session_state.token:
        headers["Authorization"] = f"Bearer {st.session_state.token}"
    
    try:
        url = f"{API_URL}{endpoint}"
        if method == "GET":
            response = requests.get(url, headers=headers, params=data)
        elif method == "POST":
            response = requests.post(url, headers=headers, json=data)
        elif method == "DELETE":
            response = requests.delete(url, headers=headers)
        
        if response.status_code == 200 or response.status_code == 201:
            return response.json()
        else:
            return None
    except requests.exceptions.ConnectionError:
        return None


def login(username: str, password: str) -> bool:
    """Login user"""
    result = api_request("/auth/login", "POST", {"username": username, "password": password})
    if result:
        st.session_state.authenticated = True
        st.session_state.token = result['access_token']
        st.session_state.user = result['user']
        return True
    return False


def register(username: str, email: str, password: str, full_name: str = None) -> bool:
    """Register new user"""
    data = {
        "username": username,
        "email": email,
        "password": password,
        "full_name": full_name
    }
    result = api_request("/auth/register", "POST", data)
    if result:
        st.session_state.authenticated = True
        st.session_state.token = result['access_token']
        st.session_state.user = result['user']
        return True
    return False


def logout():
    """Logout user"""
    st.session_state.authenticated = False
    st.session_state.token = None
    st.session_state.user = None
    st.session_state.favorites = []


def load_schools_from_db():
    """Load schools directly from database"""
    from database import get_db_connection
    conn = get_db_connection()
    df = pd.read_sql_query("SELECT * FROM schools ORDER BY world_rank", conn)
    conn.close()
    return df


def render_auth_page():
    """Render authentication page"""
    st.markdown('<h1 class="main-header">Top 100 World Universities</h1>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Explore the best universities worldwide</p>', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        tab1, tab2 = st.tabs(["Login", "Sign Up"])
        
        with tab1:
            st.markdown("### Welcome Back")
            with st.form("login_form"):
                username = st.text_input("Username", key="login_username")
                password = st.text_input("Password", type="password", key="login_password")
                submit = st.form_submit_button("Login", use_container_width=True)
                
                if submit:
                    if username and password:
                        if login(username, password):
                            st.success("Login successful!")
                            time.sleep(0.5)
                            st.rerun()
                        else:
                            st.error("Invalid username or password")
                    else:
                        st.warning("Please enter both username and password")
        
        with tab2:
            st.markdown("### Create Account")
            with st.form("register_form"):
                new_username = st.text_input("Username", key="reg_username")
                new_email = st.text_input("Email", key="reg_email")
                new_full_name = st.text_input("Full Name (optional)", key="reg_fullname")
                new_password = st.text_input("Password", type="password", key="reg_password")
                confirm_password = st.text_input("Confirm Password", type="password", key="reg_confirm")
                submit = st.form_submit_button("Sign Up", use_container_width=True)
                
                if submit:
                    if new_username and new_email and new_password:
                        if new_password != confirm_password:
                            st.error("Passwords do not match")
                        elif len(new_password) < 6:
                            st.error("Password must be at least 6 characters")
                        else:
                            if register(new_username, new_email, new_password, new_full_name):
                                st.success("Account created successfully!")
                                time.sleep(0.5)
                                st.rerun()
                            else:
                                st.error("Username or email already exists")
                    else:
                        st.warning("Please fill in all required fields")
    
    st.markdown("---")
    st.markdown("### Or continue as guest")
    if st.button("Browse Universities", use_container_width=False):
        st.session_state.authenticated = "guest"
        st.rerun()


def render_sidebar():
    """Render sidebar with navigation and filters"""
    with st.sidebar:
        st.markdown("## Navigation")
        
        if st.session_state.authenticated and st.session_state.authenticated != "guest":
            st.markdown(f"**Welcome, {st.session_state.user['username']}!**")
            if st.button("Logout", use_container_width=True):
                logout()
                st.rerun()
        elif st.session_state.authenticated == "guest":
            st.markdown("**Browsing as Guest**")
            if st.button("Login / Sign Up", use_container_width=True):
                st.session_state.authenticated = False
                st.rerun()
        
        st.markdown("---")
        
        page = st.radio(
            "Select Page",
            ["Dashboard", "Schools List", "Compare Schools", "Statistics"],
            label_visibility="collapsed"
        )
        
        if st.session_state.authenticated and st.session_state.authenticated != "guest":
            st.markdown("---")
            if st.checkbox("Show My Favorites", value=False):
                page = "Favorites"
        
        return page


def render_dashboard(df: pd.DataFrame):
    """Render main dashboard"""
    st.markdown('<h1 class="main-header">Top 100 World Universities Dashboard</h1>', unsafe_allow_html=True)
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Schools", len(df))
    with col2:
        st.metric("Countries", df['country'].nunique())
    with col3:
        st.metric("Avg Score", f"{df['overall_score'].mean():.1f}")
    with col4:
        top_country = df['country'].value_counts().idxmax()
        st.metric("Top Country", top_country)
    
    st.markdown("---")
    
    # Charts row
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### Schools by Country")
        country_counts = df['country'].value_counts().head(15)
        fig = px.bar(
            x=country_counts.values,
            y=country_counts.index,
            orientation='h',
            color=country_counts.values,
            color_continuous_scale='Viridis'
        )
        fig.update_layout(
            showlegend=False,
            xaxis_title="Number of Schools",
            yaxis_title="",
            height=400,
            coloraxis_showscale=False
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("### Score Distribution")
        fig = px.histogram(
            df, 
            x='overall_score',
            nbins=20,
            color_discrete_sequence=['#667eea']
        )
        fig.update_layout(
            xaxis_title="Overall Score",
            yaxis_title="Number of Schools",
            height=400
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # World map
    st.markdown("### Global Distribution")
    country_data = df.groupby('country').agg({
        'overall_score': 'mean',
        'name': 'count'
    }).reset_index()
    country_data.columns = ['country', 'avg_score', 'count']
    
    fig = px.choropleth(
        country_data,
        locations='country',
        locationmode='country names',
        color='count',
        hover_name='country',
        hover_data={'avg_score': ':.1f', 'count': True},
        color_continuous_scale='Blues',
        title=''
    )
    fig.update_layout(
        height=500,
        geo=dict(showframe=False, showcoastlines=True)
    )
    st.plotly_chart(fig, use_container_width=True)
    
    # Top 10 universities
    st.markdown("### Top 10 Universities")
    top_10 = df.head(10)
    
    for _, school in top_10.iterrows():
        col1, col2, col3 = st.columns([1, 4, 2])
        with col1:
            st.markdown(f"<span class='rank-badge'>#{int(school['world_rank'])}</span>", unsafe_allow_html=True)
        with col2:
            st.markdown(f"**{school['name']}**")
            st.caption(f"{school['city']}, {school['country']}")
        with col3:
            st.markdown(f"**Score: {school['overall_score']:.1f}**")


def render_schools_list(df: pd.DataFrame):
    """Render schools list with filters"""
    st.markdown("## All Universities")
    
    # Filters
    col1, col2, col3 = st.columns(3)
    
    with col1:
        search = st.text_input("Search by name", "")
    with col2:
        countries = ["All"] + sorted(df['country'].unique().tolist())
        selected_country = st.selectbox("Filter by Country", countries)
    with col3:
        sort_options = {
            "World Rank": "world_rank",
            "Overall Score": "overall_score",
            "Quality of Education": "quality_of_education",
            "Alumni Employment": "alumni_employment",
            "Quality of Faculty": "quality_of_faculty"
        }
        sort_by = st.selectbox("Sort by", list(sort_options.keys()))
    
    # Apply filters
    filtered_df = df.copy()
    
    if search:
        filtered_df = filtered_df[
            filtered_df['name'].str.lower().str.contains(search.lower()) |
            filtered_df['city'].str.lower().str.contains(search.lower())
        ]
    
    if selected_country != "All":
        filtered_df = filtered_df[filtered_df['country'] == selected_country]
    
    # Sort
    sort_col = sort_options[sort_by]
    ascending = sort_col == "world_rank"
    filtered_df = filtered_df.sort_values(sort_col, ascending=ascending)
    
    st.markdown(f"**Showing {len(filtered_df)} universities**")
    
    # Display as table
    display_cols = ['world_rank', 'name', 'country', 'city', 'overall_score', 
                    'quality_of_education', 'alumni_employment']
    
    st.dataframe(
        filtered_df[display_cols].rename(columns={
            'world_rank': 'Rank',
            'name': 'University',
            'country': 'Country',
            'city': 'City',
            'overall_score': 'Score',
            'quality_of_education': 'Education',
            'alumni_employment': 'Employment'
        }),
        use_container_width=True,
        hide_index=True
    )


def render_compare(df: pd.DataFrame):
    """Render school comparison page"""
    st.markdown("## Compare Universities")
    
    school_names = df['name'].tolist()
    
    col1, col2 = st.columns(2)
    
    with col1:
        school1 = st.selectbox("Select First University", school_names, index=0)
    with col2:
        school2 = st.selectbox("Select Second University", school_names, index=1)
    
    if school1 and school2:
        s1 = df[df['name'] == school1].iloc[0]
        s2 = df[df['name'] == school2].iloc[0]
        
        # Comparison metrics
        metrics = [
            'overall_score', 'quality_of_education', 'alumni_employment',
            'quality_of_faculty', 'publications', 'influence', 'citations', 'patents'
        ]
        
        metric_labels = [
            'Overall Score', 'Education Quality', 'Alumni Employment',
            'Faculty Quality', 'Publications', 'Influence', 'Citations', 'Patents'
        ]
        
        # Radar chart
        fig = go.Figure()
        
        fig.add_trace(go.Scatterpolar(
            r=[s1[m] for m in metrics],
            theta=metric_labels,
            fill='toself',
            name=school1[:30]
        ))
        
        fig.add_trace(go.Scatterpolar(
            r=[s2[m] for m in metrics],
            theta=metric_labels,
            fill='toself',
            name=school2[:30]
        ))
        
        fig.update_layout(
            polar=dict(radialaxis=dict(visible=True, range=[80, 100])),
            showlegend=True,
            height=500
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Side by side comparison
        st.markdown("### Detailed Comparison")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown(f"#### {school1}")
            st.markdown(f"**Rank:** #{int(s1['world_rank'])}")
            st.markdown(f"**Location:** {s1['city']}, {s1['country']}")
            st.markdown(f"**Overall Score:** {s1['overall_score']:.1f}")
            for m, l in zip(metrics[1:], metric_labels[1:]):
                st.markdown(f"- {l}: {s1[m]:.1f}")
        
        with col2:
            st.markdown(f"#### {school2}")
            st.markdown(f"**Rank:** #{int(s2['world_rank'])}")
            st.markdown(f"**Location:** {s2['city']}, {s2['country']}")
            st.markdown(f"**Overall Score:** {s2['overall_score']:.1f}")
            for m, l in zip(metrics[1:], metric_labels[1:]):
                st.markdown(f"- {l}: {s2[m]:.1f}")


def render_statistics(df: pd.DataFrame):
    """Render statistics page"""
    st.markdown("## University Statistics")
    
    tab1, tab2, tab3 = st.tabs(["By Country", "By Metrics", "Trends"])
    
    with tab1:
        st.markdown("### Universities by Country")
        
        country_stats = df.groupby('country').agg({
            'overall_score': ['mean', 'max', 'min', 'count']
        }).round(2)
        country_stats.columns = ['Avg Score', 'Max Score', 'Min Score', 'Count']
        country_stats = country_stats.sort_values('Count', ascending=False)
        
        st.dataframe(country_stats, use_container_width=True)
        
        # Pie chart
        fig = px.pie(
            values=country_stats['Count'].head(10),
            names=country_stats.head(10).index,
            title='Top 10 Countries by Number of Universities'
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with tab2:
        st.markdown("### Metric Analysis")
        
        metric = st.selectbox(
            "Select Metric",
            ['overall_score', 'quality_of_education', 'alumni_employment',
             'quality_of_faculty', 'publications', 'influence', 'citations', 'patents']
        )
        
        fig = px.scatter(
            df,
            x='world_rank',
            y=metric,
            color='country',
            hover_name='name',
            title=f'{metric.replace("_", " ").title()} vs World Rank'
        )
        fig.update_layout(height=500)
        st.plotly_chart(fig, use_container_width=True)
        
        # Correlation heatmap
        st.markdown("### Metric Correlations")
        metrics_df = df[['overall_score', 'quality_of_education', 'alumni_employment',
                         'quality_of_faculty', 'publications', 'influence', 'citations', 'patents']]
        
        corr = metrics_df.corr()
        fig = px.imshow(
            corr,
            labels=dict(color="Correlation"),
            color_continuous_scale='RdBu_r',
            aspect='auto'
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with tab3:
        st.markdown("### Rank Distribution")
        
        # Rank range distribution
        df['rank_range'] = pd.cut(
            df['world_rank'],
            bins=[0, 10, 25, 50, 75, 100],
            labels=['Top 10', '11-25', '26-50', '51-75', '76-100']
        )
        
        rank_stats = df.groupby('rank_range').agg({
            'overall_score': 'mean',
            'name': 'count'
        }).reset_index()
        rank_stats.columns = ['Rank Range', 'Avg Score', 'Count']
        
        fig = px.bar(
            rank_stats,
            x='Rank Range',
            y='Avg Score',
            color='Count',
            title='Average Score by Rank Range'
        )
        st.plotly_chart(fig, use_container_width=True)


def main():
    """Main application"""
    # Check authentication
    if not st.session_state.authenticated:
        render_auth_page()
        return
    
    # Load data directly from database
    try:
        df = load_schools_from_db()
    except Exception as e:
        st.error(f"Error loading data: {e}")
        st.info("Please ensure the database is initialized.")
        return
    
    # Render sidebar and get selected page
    page = render_sidebar()
    
    # Render selected page
    if page == "Dashboard":
        render_dashboard(df)
    elif page == "Schools List":
        render_schools_list(df)
    elif page == "Compare Schools":
        render_compare(df)
    elif page == "Statistics":
        render_statistics(df)
    elif page == "Favorites":
        st.markdown("## My Favorite Universities")
        favorites = api_request("/favorites", auth=True)
        if favorites:
            fav_df = pd.DataFrame(favorites)
            st.dataframe(fav_df[['world_rank', 'name', 'country', 'overall_score']], 
                        use_container_width=True, hide_index=True)
        else:
            st.info("You haven't added any favorites yet.")


if __name__ == "__main__":
    main()
