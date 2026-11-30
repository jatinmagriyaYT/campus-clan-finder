import streamlit as st
import pandas as pd
import numpy as np
import io
import os
import json
import hashlib
import base64
from allocator import allocate_clans_balanced, generate_sample_data, DEFAULT_CLANS

# Page configuration
st.set_page_config(
    page_title="College Clan Portal",
    layout="wide",
    initial_sidebar_state="expanded"
)

import streamlit.components.v1 as components

# College Background Image URL
COLLEGE_BG_URL = "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcR67HV91q9oTsCFV5_s3Sit3wkPIKaJ2W_n-L-B4qCyaLb1GfvDgMNUhfVp&s=10"

# Custom Styling (Bespoke Glassmorphic UI)
st.markdown(f"""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;600&display=swap');

    :root {{
        --glass-bg: rgba(255, 255, 255, 0.42);
        --glass-bg-strong: rgba(255, 255, 255, 0.58);
        --glass-border: rgba(255, 255, 255, 0.55);
        --glass-highlight: rgba(255, 255, 255, 0.75);
        --text-primary: #09090B;
        --text-secondary: #3F3F46;
    }}

    html, body, [class*="css"] {{
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
        color: var(--text-primary);
    }}

    /* Full-bleed College Campus Background (untouched, no dark overlay) */
    .stApp {{
        background-image: url("{COLLEGE_BG_URL}");
        background-size: cover;
        background-position: center center;
        background-attachment: fixed;
        background-repeat: no-repeat;
    }}

    /* Hide default Streamlit chrome & heading anchor links */
    #MainMenu, footer {{ visibility: hidden; }}
    header[data-testid="stHeader"] {{
        background: transparent !important;
        backdrop-filter: none !important;
    }}
    h1 a, h2 a, h3 a, h4 a, [data-testid="stHeaderActionElements"] {{
        display: none !important;
        pointer-events: none !important;
    }}

    .block-container {{
        padding-top: 2rem !important;
        padding-bottom: 3rem !important;
        max-width: 1200px !important;
    }}

    /* Hero Header */
    .main-header {{
        position: relative;
        background: var(--glass-bg);
        backdrop-filter: blur(20px) saturate(140%);
        -webkit-backdrop-filter: blur(20px) saturate(140%);
        border: 1px solid var(--glass-border);
        box-shadow: 0 20px 50px rgba(0, 0, 0, 0.35), inset 0 1px 0 var(--glass-highlight);
        padding: 2.25rem 2.5rem;
        border-radius: 20px;
        margin-bottom: 1.75rem;
        overflow: hidden;
    }}

    .main-header::before {{
        content: "";
        position: absolute;
        top: 0; left: 0; right: 0;
        height: 1px;
        background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.35), transparent);
    }}

    .header-kicker {{
        display: inline-flex;
        align-items: center;
        gap: 8px;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.72rem;
        font-weight: 600;
        letter-spacing: 0.1em;
        text-transform: uppercase;
        color: #18181B;
        background: rgba(255, 255, 255, 0.45);
        border: 1px solid rgba(255, 255, 255, 0.65);
        padding: 0.32rem 0.85rem;
        border-radius: 999px;
        margin-bottom: 0.9rem;
    }}

    .header-kicker .dot {{
        width: 6px;
        height: 6px;
        border-radius: 50%;
        background: #09090B;
    }}

    .main-header h1 {{
        font-weight: 800;
        font-size: 2.25rem;
        line-height: 1.15;
        margin: 0 0 0.55rem 0;
        letter-spacing: -0.03em;
        color: #09090B;
    }}

    .main-header p {{
        font-size: 1rem;
        color: #27272A;
        margin: 0;
        max-width: 760px;
        line-height: 1.55;
    }}

    /* Segmented Capsule Glass Tabs */
    .stTabs [data-baseweb="tab-list"] {{
        gap: 8px;
        background: var(--glass-bg);
        backdrop-filter: blur(16px);
        -webkit-backdrop-filter: blur(16px);
        padding: 6px;
        border-radius: 999px !important;
        border: 1px solid var(--glass-border);
        margin-bottom: 1.25rem;
        width: fit-content;
    }}

    .stTabs [data-baseweb="tab"] {{
        border-radius: 999px !important;
        padding: 0.55rem 1.4rem;
        font-weight: 600;
        font-size: 0.92rem;
        color: #3F3F46 !important;
        background: transparent !important;
        border: none !important;
        transition: all 0.2s ease;
    }}

    .stTabs [data-baseweb="tab"]:hover {{
        color: #09090B !important;
        background: rgba(255, 255, 255, 0.35) !important;
    }}

    .stTabs [aria-selected="true"] {{
        color: #09090B !important;
        background: rgba(255, 255, 255, 0.72) !important;
        box-shadow: 0 2px 10px rgba(0, 0, 0, 0.08), inset 0 1px 0 rgba(255, 255, 255, 0.9);
    }}

    .stTabs [data-baseweb="tab-highlight"] {{
        display: none !important;
    }}

    /* Glassmorphic Inputs, Selectboxes & File Uploader */
    .stTextInput > div > div > input,
    .stSelectbox > div > div {{
        background: rgba(255, 255, 255, 0.52) !important;
        backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.65) !important;
        border-radius: 12px !important;
        color: #09090B !important;
        font-size: 0.95rem !important;
        transition: border-color 0.2s ease, box-shadow 0.2s ease;
    }}

    .stTextInput > div > div > input:focus {{
        border-color: rgba(9, 9, 11, 0.45) !important;
        box-shadow: 0 0 0 3px rgba(255, 255, 255, 0.45) !important;
    }}

    [data-testid="stFileUploader"] {{
        background: rgba(255, 255, 255, 0.42);
        backdrop-filter: blur(14px);
        border: 1px dashed rgba(9, 9, 11, 0.25);
        border-radius: 16px;
        padding: 1rem;
    }}

    /* Buttons */
    .stButton > button, .stDownloadButton > button {{
        border-radius: 12px !important;
        font-weight: 600 !important;
        letter-spacing: -0.01em;
        border: 1px solid rgba(255, 255, 255, 0.65) !important;
        background: rgba(255, 255, 255, 0.48) !important;
        color: #09090B !important;
        backdrop-filter: blur(10px);
        transition: all 0.2s ease !important;
    }}

    .stButton > button:hover, .stDownloadButton > button:hover {{
        background: rgba(255, 255, 255, 0.72) !important;
        border-color: rgba(255, 255, 255, 0.9) !important;
    }}

    .stButton > button[kind="primary"], .stDownloadButton > button[kind="primary"] {{
        background: #09090B !important;
        color: #FAFAFA !important;
        border: 1px solid #09090B !important;
        box-shadow: 0 6px 20px rgba(0, 0, 0, 0.18);
    }}

    .stButton > button[kind="primary"]:hover, .stDownloadButton > button[kind="primary"]:hover {{
        background: #18181B !important;
        box-shadow: 0 8px 25px rgba(0, 0, 0, 0.25);
    }}

    /* Metrics & Expanders */
    [data-testid="stMetric"] {{
        background: var(--glass-bg);
        backdrop-filter: blur(16px);
        -webkit-backdrop-filter: blur(16px);
        border: 1px solid var(--glass-border);
        border-radius: 16px;
        padding: 1.1rem 1.25rem;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.2), inset 0 1px 0 var(--glass-highlight);
    }}

    [data-testid="stMetricLabel"] {{
        color: #94A3B8 !important;
        font-weight: 600 !important;
    }}

    [data-testid="stMetricValue"] {{
        color: #F8FAFC !important;
        font-weight: 700 !important;
    }}

    [data-testid="stExpander"] {{
        background: var(--glass-bg) !important;
        backdrop-filter: blur(14px);
        border: 1px solid var(--glass-border) !important;
        border-radius: 14px !important;
    }}

    /* Clan Result Card (Refined Glassmorphism) */
    .clan-card {{
        position: relative;
        background: var(--glass-bg-strong);
        backdrop-filter: blur(22px) saturate(140%);
        -webkit-backdrop-filter: blur(22px) saturate(140%);
        border: 1px solid var(--glass-border);
        box-shadow: 0 20px 45px rgba(0, 0, 0, 0.12), inset 0 1px 0 var(--glass-highlight);
        padding: 2rem 2.25rem;
        border-radius: 20px;
        color: #09090B;
        margin: 1.5rem 0;
        overflow: hidden;
        animation: cardReveal 0.45s cubic-bezier(0.16, 1, 0.3, 1);
    }}

    @keyframes cardReveal {{
        from {{ opacity: 0; transform: translateY(14px) scale(0.99); }}
        to {{ opacity: 1; transform: translateY(0) scale(1); }}
    }}

    .clan-phoenix {{ border-top: 2px solid rgba(255, 255, 255, 0.45); }}
    .clan-poseidon {{ border-top: 2px solid rgba(255, 255, 255, 0.45); }}
    .clan-titans {{ border-top: 2px solid rgba(255, 255, 255, 0.45); }}
    .clan-valiant {{ border-top: 2px solid rgba(255, 255, 255, 0.45); }}
    .clan-generic {{ border-top: 2px solid rgba(255, 255, 255, 0.45); }}

    .clan-badge {{
        display: inline-flex;
        align-items: center;
        gap: 6px;
        padding: 0.35rem 0.9rem;
        border-radius: 999px;
        background: rgba(255, 255, 255, 0.55);
        border: 1px solid rgba(255, 255, 255, 0.75);
        font-family: 'JetBrains Mono', monospace;
        font-weight: 600;
        font-size: 0.75rem;
        margin-bottom: 1rem;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        color: #18181B;
    }}

    .student-detail-item {{
        background: rgba(255, 255, 255, 0.45);
        border: 1px solid rgba(255, 255, 255, 0.65);
        backdrop-filter: blur(8px);
        border-radius: 12px;
        padding: 0.85rem 1.1rem;
        font-size: 0.92rem;
        color: #09090B;
    }}

    .student-detail-item strong {{
        display: block;
        font-size: 0.72rem;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: #52525B;
        margin-bottom: 0.25rem;
    }}

    .mono-id {{
        font-family: 'JetBrains Mono', monospace;
        font-weight: 600;
        color: #09090B;
    }}

    /* Bespoke Active Clan Stats Grid */
    .clan-stats-grid {{
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
        gap: 14px;
        margin-top: 0.75rem;
    }}

    .clan-stat-card {{
        background: var(--glass-bg);
        backdrop-filter: blur(14px);
        -webkit-backdrop-filter: blur(14px);
        border: 1px solid var(--glass-border);
        border-radius: 16px;
        padding: 1.25rem 1.4rem;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.2), inset 0 1px 0 var(--glass-highlight);
        transition: transform 0.2s ease, border-color 0.2s ease;
    }}

    .clan-stat-card:hover {{
        border-color: rgba(255, 255, 255, 0.75);
    }}

    .clan-stat-label {{
        font-size: 0.78rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: #3F3F46;
        margin-bottom: 0.45rem;
    }}

    .clan-stat-value {{
        font-family: 'JetBrains Mono', monospace;
        font-size: 1.75rem;
        font-weight: 700;
        color: #09090B;
        line-height: 1.1;
    }}

    .clan-stat-sub {{
        font-size: 0.78rem;
        color: #52525B;
        margin-top: 0.3rem;
    }}
</style>
""", unsafe_allow_html=True)

DATA_FILE_CSV = "data/college_clans.csv"
ADMIN_CONFIG_FILE = "data/admin_config.json"
CLAN_LOGOS_FILE = "data/clan_logos.json"
CLAN_LOGOS_DIR = "data/clan_logos"
DEFAULT_RANDOM_CLANS = ["Nova", "Orion", "Vortex", "Aether"]

def load_clan_logos() -> dict:
    if os.path.exists(CLAN_LOGOS_FILE):
        try:
            with open(CLAN_LOGOS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {}

def save_clan_logo(clan_name: str, uploaded_file) -> str:
    os.makedirs(CLAN_LOGOS_DIR, exist_ok=True)
    ext = os.path.splitext(uploaded_file.name)[1].lower() or ".png"
    safe_name = "".join(c if c.isalnum() else "_" for c in clan_name).strip("_") or "clan"
    out_path = os.path.join(CLAN_LOGOS_DIR, f"{safe_name}{ext}")
    with open(out_path, "wb") as f:
        f.write(uploaded_file.getbuffer())
    logos = load_clan_logos()
    logos[clan_name] = out_path
    with open(CLAN_LOGOS_FILE, "w", encoding="utf-8") as f:
        json.dump(logos, f, indent=2)
    return out_path

def get_clan_logo_html(clan_name: str, size: int = 44) -> str:
    logos = load_clan_logos()
    path = logos.get(clan_name)
    if path and os.path.exists(path):
        ext = os.path.splitext(path)[1].lower().lstrip(".")
        mime = "svg+xml" if ext == "svg" else ("jpeg" if ext in ("jpg", "jpeg") else ext)
        with open(path, "rb") as f:
            b64 = base64.b64encode(f.read()).decode("utf-8")
        return f'<img src="data:image/{mime};base64,{b64}" alt="{clan_name}" style="width:{size}px;height:{size}px;object-fit:cover;border-radius:12px;border:1px solid rgba(255,255,255,0.75);box-shadow:0 4px 12px rgba(0,0,0,0.12);flex-shrink:0;">'
    initial = (str(clan_name).strip()[:1] or "C").upper()
    return f'<span style="display:inline-flex;align-items:center;justify-content:center;width:{size}px;height:{size}px;border-radius:12px;background:rgba(9,9,11,0.88);color:#FAFAFA;font-weight:800;font-size:{int(size*0.48)}px;flex-shrink:0;">{initial}</span>'

def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()

def load_admin_config() -> dict:
    if os.path.exists(ADMIN_CONFIG_FILE):
        try:
            with open(ADMIN_CONFIG_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                if "username" in data and "password_hash" in data:
                    return data
        except Exception:
            pass
    default_cfg = {
        "username": "admin",
        "password_hash": hash_password("admin91650")
    }
    os.makedirs("data", exist_ok=True)
    with open(ADMIN_CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(default_cfg, f, indent=2)
    return default_cfg

def save_admin_config(username: str, new_password: str):
    os.makedirs("data", exist_ok=True)
    cfg = {
        "username": username,
        "password_hash": hash_password(new_password)
    }
    with open(ADMIN_CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=2)

def load_current_database():
    """Load the current allocated database."""
    if os.path.exists(DATA_FILE_CSV):
        try:
            return pd.read_csv(DATA_FILE_CSV, dtype=str)
        except Exception:
            pass
    # Fallback: create fresh sample data
    sample_df = generate_sample_data(120)
    allocated = allocate_clans_balanced(sample_df, 'Enrollment_No', 'Department', clan_names=DEFAULT_RANDOM_CLANS)
    os.makedirs("data", exist_ok=True)
    allocated.to_csv(DATA_FILE_CSV, index=False)
    return allocated.astype(str)

def get_clan_style_class(clan_name: str) -> str:
    clan_lower = str(clan_name).lower()
    if any(k in clan_lower for k in ["phoenix", "agni", "fire", "red"]):
        return "clan-phoenix"
    elif any(k in clan_lower for k in ["poseidon", "jal", "water", "blue"]):
        return "clan-poseidon"
    elif any(k in clan_lower for k in ["titan", "prithvi", "earth", "green"]):
        return "clan-titans"
    elif any(k in clan_lower for k in ["valiant", "vayu", "air", "thunder", "yellow", "gold"]):
        return "clan-valiant"
    return "clan-generic"

def get_clan_icon(clan_name: str) -> str:
    return ""

# Initialize Session State
if "db" not in st.session_state:
    st.session_state.db = load_current_database()

# Header
st.markdown("""
<div class="main-header">
    <div class="header-kicker"><span class="dot"></span> CAMPUS CLAN MANAGEMENT SYSTEM</div>
    <h1>College Clan Allocation &amp; Search Portal</h1>
    <p>Enter your enrollment number to view your assigned clan, or upload a student roster to distribute all departments equally across 4 clans.</p>
</div>
""", unsafe_allow_html=True)

# Navigation Tabs
tab_search, tab_admin = st.tabs([
    "Check My Clan",
    "Admin Panel"
])

# -------------------------------------------------------------
# TAB 1: SEARCH ENROLLMENT
# -------------------------------------------------------------
with tab_search:
    st.subheader("Find Your Allocated Clan")
    st.write("Enter your **Enrollment Number / Roll Number** below to check your clan:")

    # Find enrollment column
    cols = list(st.session_state.db.columns)
    enrollment_col = None
    for c in cols:
        if any(term in c.lower() for term in ["enroll", "roll", "scholar", "id"]):
            enrollment_col = c
            break
    if not enrollment_col and len(cols) > 0:
        enrollment_col = cols[0]

    # Search bar in columns
    col_input, col_btn = st.columns([4, 1])
    with col_input:
        user_input = st.text_input(
            "Enrollment Number",
            placeholder="e.g. 0101CS231001 or 0101ME231025",
            label_visibility="collapsed"
        )
    with col_btn:
        search_pressed = st.button("Search Clan", type="primary", use_container_width=True)

    # Process search
    if user_input or search_pressed:
        clean_input = user_input.strip().upper()
        if not clean_input:
            st.warning("Please enter an enrollment number.")
        else:
            db = st.session_state.db
            # Case-insensitive and trimmed search
            match = db[db[enrollment_col].astype(str).str.strip().str.upper() == clean_input]
            
            if not match.empty:
                student = match.iloc[0]
                clan_name = student.get("Clan", "Unassigned")
                student_name = student.get("Name", "Student")
                dept = student.get("Department", "General")
                year = student.get("Year", "")
                
                style_class = get_clan_style_class(clan_name)
                icon = get_clan_icon(clan_name)

                # Clan Display Card (zero-indented HTML so Markdown never treats it as a code block)
                clan_logo_html = get_clan_logo_html(clan_name, size=52)
                year_html = f'<div class="student-detail-item"><strong>Year</strong>{year}</div>' if year else ''
                card_html = (
                    f'<div class="clan-card {style_class}">'
                    f'<div class="clan-badge">Official Clan Allocation</div>'
                    f'<div style="display:flex;align-items:center;gap:14px;margin-bottom:0.35rem;">'
                    f'{clan_logo_html}'
                    f'<h1 style="font-size: 2.4rem; margin: 0; font-weight: 800; letter-spacing: -0.03em;">{clan_name}</h1>'
                    f'</div>'
                    f'<p style="font-size: 1.02rem; color: #3F3F46; margin-top: 0.35rem; margin-bottom: 1.5rem;">You are officially assigned to represent <strong style="color:#09090B;">{clan_name}</strong>.</p>'
                    f'<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 12px; margin-top: 1rem;">'
                    f'<div class="student-detail-item"><strong>Student Name</strong>{student_name}</div>'
                    f'<div class="student-detail-item"><strong>Enrollment No</strong><span class="mono-id">{student[enrollment_col]}</span></div>'
                    f'<div class="student-detail-item"><strong>Department</strong>{dept}</div>'
                    f'{year_html}'
                    f'</div></div>'
                )
                st.markdown(card_html, unsafe_allow_html=True)

                # Show team members from same department in this clan
                dept_col = None
                for c in db.columns:
                    if "dept" in c.lower() or "branch" in c.lower():
                        dept_col = c
                        break

                if dept_col and dept:
                    teammates = db[(db["Clan"] == clan_name) & (db[dept_col] == dept) & (db[enrollment_col].astype(str).str.strip().str.upper() != clean_input)]
                    if not teammates.empty:
                        with st.expander(f"Clan Teammates from {dept} ({len(teammates)} members)"):
                            display_cols = [c for c in [enrollment_col, "Name", dept_col, "Year"] if c in teammates.columns]
                            st.dataframe(teammates[display_cols], use_container_width=True, hide_index=True)
            else:
                st.error(f"Enrollment Number **'{clean_input}'** was not found in the current roster.")
                st.info("Please check the spelling or contact the administrator to upload the updated roster.")


# -------------------------------------------------------------
# TAB 2: ADMIN PANEL
# -------------------------------------------------------------
with tab_admin:
    if "admin_logged_in" not in st.session_state:
        st.session_state.admin_logged_in = False

    admin_cfg = load_admin_config()

    if not st.session_state.admin_logged_in:
        st.subheader("Admin Login")
        st.write("Sign in to manage student rosters, clan names, and portal settings.")
        with st.form("admin_login_form"):
            login_user = st.text_input("Username", placeholder="Enter admin username")
            login_pass = st.text_input("Password", type="password", placeholder="Enter admin password")
            submitted = st.form_submit_button("Sign In", type="primary")
            if submitted:
                if login_user.strip() == admin_cfg["username"] and hash_password(login_pass) == admin_cfg["password_hash"]:
                    st.session_state.admin_logged_in = True
                    st.rerun()
                else:
                    st.error("Invalid username or password.")
    else:
        top_col1, top_col2 = st.columns([5, 1])
        with top_col1:
            st.subheader("Admin Dashboard")
        with top_col2:
            if st.button("Logout", use_container_width=True):
                st.session_state.admin_logged_in = False
                st.rerun()

        # 1. Active Clan Distribution (moved from Home page)
        st.markdown("### Active Clan Distribution")
        if "Clan" in st.session_state.db.columns:
            clan_counts = st.session_state.db["Clan"].value_counts()
            total_students = int(clan_counts.sum())
            stat_cols = st.columns(len(clan_counts))
            for idx, (c_name, count) in enumerate(clan_counts.items()):
                pct = round((count / total_students) * 100, 1) if total_students > 0 else 0
                with stat_cols[idx]:
                    st.metric(label=str(c_name), value=f"{count}", delta=f"{pct}% of roster")

        st.markdown("<div style='margin-top: 2rem;'></div>", unsafe_allow_html=True)

        admin_sec_upload, admin_sec_edit, admin_sec_dir, admin_sec_pass = st.tabs([
            "Upload & Allocate",
            "Edit Clan Names",
            "Directory & Stats",
            "Security"
        ])

        # --- SUBTAB 1: UPLOAD & ALLOCATE (MULTI-FORMAT) ---
        with admin_sec_upload:
            st.markdown("#### Upload Student Roster (Excel, CSV, JSON, TSV, Parquet)")
            st.markdown("""
            - Reads your student roster across multiple **Departments / Branches**.
            - **Distributes students from every department equally across 4 Clans** so no single department dominates any clan.
            """)

            col_up, col_actions = st.columns([3, 2])
            with col_up:
                uploaded_file = st.file_uploader(
                    "Upload Roster File (.xlsx, .xls, .csv, .json, .tsv, .parquet)",
                    type=["xlsx", "xls", "csv", "json", "tsv", "parquet"],
                    help="Supports Excel, CSV, JSON, TSV, and Parquet files."
                )

            with col_actions:
                st.write("**Quick Actions:**")
                template_df = pd.DataFrame({
                    "Enrollment_No": ["0101CS231001", "0101ME231002", "0101EC231003", "0101CE231004"],
                    "Name": ["Aarav Sharma", "Aditi Verma", "Chinmay Joshi", "Priya Patel"],
                    "Department": ["Computer Science", "Mechanical", "Electronics", "Civil"],
                    "Year": ["3rd Year", "3rd Year", "2nd Year", "4th Year"]
                })
                buffer = io.BytesIO()
                template_df.to_excel(buffer, index=False)
                st.download_button(
                    label="Download Sample Excel Template",
                    data=buffer.getvalue(),
                    file_name="college_students_template.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    help="Download a clean pre-formatted template to fill student data."
                )

                if st.button("Reset to Default 120-Student Demo Dataset"):
                    sample_df = generate_sample_data(120)
                    allocated = allocate_clans_balanced(sample_df, 'Enrollment_No', 'Department', clan_names=DEFAULT_RANDOM_CLANS)
                    st.session_state.db = allocated
                    allocated.to_csv(DATA_FILE_CSV, index=False)
                    st.success("Demo data loaded successfully.")

            if uploaded_file is not None:
                try:
                    fname = uploaded_file.name.lower()
                    if fname.endswith(".csv"):
                        raw_df = pd.read_csv(uploaded_file, dtype=str)
                    elif fname.endswith(".tsv"):
                        raw_df = pd.read_csv(uploaded_file, sep="\t", dtype=str)
                    elif fname.endswith(".json"):
                        raw_df = pd.read_json(uploaded_file, dtype=str)
                    elif fname.endswith(".parquet"):
                        raw_df = pd.read_parquet(uploaded_file).astype(str)
                    else:
                        raw_df = pd.read_excel(uploaded_file, dtype=str)

                    st.success(f"File **{uploaded_file.name}** uploaded successfully. Found **{len(raw_df)}** records.")

                    with st.expander("Preview Uploaded Data (First 5 Rows)"):
                        st.dataframe(raw_df.head(), use_container_width=True)

                    st.markdown("---")
                    st.markdown("#### Step 1: Column Mapping")
                    col_names = list(raw_df.columns)

                    c1, c2, c3 = st.columns(3)
                    def get_default_index(pattern_list, options):
                        for i, col in enumerate(options):
                            if any(p in col.lower() for p in pattern_list):
                                return i
                        return 0

                    with c1:
                        sel_enrollment = st.selectbox(
                            "Enrollment / Roll No Column *",
                            options=col_names,
                            index=get_default_index(["enroll", "roll", "scholar", "id"], col_names)
                        )
                    with c2:
                        sel_name = st.selectbox(
                            "Student Name Column",
                            options=col_names,
                            index=get_default_index(["name", "student"], col_names)
                        )
                    with c3:
                        sel_dept = st.selectbox(
                            "Department / Branch Column *",
                            options=col_names,
                            index=get_default_index(["dept", "branch", "stream"], col_names)
                        )

                    st.markdown("#### Step 2: Customize 4 Clan Names")
                    cn1, cn2, cn3, cn4 = st.columns(4)
                    with cn1:
                        clan_1 = st.text_input("Clan 1 Name", value=DEFAULT_RANDOM_CLANS[0])
                    with cn2:
                        clan_2 = st.text_input("Clan 2 Name", value=DEFAULT_RANDOM_CLANS[1])
                    with cn3:
                        clan_3 = st.text_input("Clan 3 Name", value=DEFAULT_RANDOM_CLANS[2])
                    with cn4:
                        clan_4 = st.text_input("Clan 4 Name", value=DEFAULT_RANDOM_CLANS[3])

                    custom_clan_names = [clan_1.strip(), clan_2.strip(), clan_3.strip(), clan_4.strip()]

                    st.markdown("#### Step 3: Generate Balanced Allocation")
                    if st.button("Divide Students Equally Across 4 Clans", type="primary"):
                        with st.spinner("Balancing and dividing students across all departments..."):
                            allocated_df = allocate_clans_balanced(
                                df=raw_df,
                                enrollment_col=sel_enrollment,
                                dept_col=sel_dept,
                                clan_names=custom_clan_names
                            )
                            st.session_state.newly_allocated = allocated_df

                    if "newly_allocated" in st.session_state:
                        alloc_df = st.session_state.newly_allocated
                        st.success("All members have been equally distributed into 4 Clans.")

                        st.markdown("#### Department vs Clan Breakdown")
                        crosstab_df = pd.crosstab(alloc_df[sel_dept], alloc_df["Clan"], margins=True, margins_name="Total")
                        st.dataframe(crosstab_df, use_container_width=True)

                        dl_col1, dl_col2 = st.columns(2)
                        with dl_col1:
                            out_buffer = io.BytesIO()
                            alloc_df.to_excel(out_buffer, index=False)
                            st.download_button(
                                label="Download Allocated Excel (.xlsx)",
                                data=out_buffer.getvalue(),
                                file_name="allocated_clans_final.xlsx",
                                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                                type="primary",
                                use_container_width=True
                            )
                        with dl_col2:
                            if st.button("Set as Active Live Database", use_container_width=True):
                                st.session_state.db = alloc_df
                                alloc_df.to_csv(DATA_FILE_CSV, index=False)
                                st.success("Active database updated.")

                except Exception as e:
                    st.error(f"Error processing file: {str(e)}")

        # --- SUBTAB 2: EDIT CLAN NAMES & LOGOS ---
        with admin_sec_edit:
            st.markdown("#### Edit Clan Names & Logos")
            st.write("Rename any active clan or upload a custom logo image for each clan.")
            db = st.session_state.db
            if "Clan" not in db.columns or db["Clan"].dropna().empty:
                st.info("No clans found in the active database.")
            else:
                current_clans = sorted(list(db["Clan"].dropna().unique()))
                with st.form("edit_clan_names_form"):
                    rename_map = {}
                    cols_edit = st.columns(min(len(current_clans), 4))
                    for idx, cname in enumerate(current_clans):
                        with cols_edit[idx % 4]:
                            st.markdown(f'<div style="display:flex;align-items:center;gap:10px;margin-bottom:8px;">{get_clan_logo_html(cname, size=36)}<strong style="font-size:0.95rem;">{cname}</strong></div>', unsafe_allow_html=True)
                            new_val = st.text_input(f"Rename '{cname}'", value=cname, key=f"rename_{idx}")
                            rename_map[cname] = new_val.strip() if new_val.strip() else cname
                    if st.form_submit_button("Save Clan Names", type="primary"):
                        updated_db = db.copy()
                        updated_db["Clan"] = updated_db["Clan"].replace(rename_map)
                        st.session_state.db = updated_db
                        updated_db.to_csv(DATA_FILE_CSV, index=False)
                        # Preserve logo mappings when clan is renamed
                        logos = load_clan_logos()
                        new_logos = {}
                        for old_k, v in logos.items():
                            new_k = rename_map.get(old_k, old_k)
                            new_logos[new_k] = v
                        os.makedirs("data", exist_ok=True)
                        with open(CLAN_LOGOS_FILE, "w", encoding="utf-8") as f:
                            json.dump(new_logos, f, indent=2)
                        st.success("Clan names updated and saved.")
                        st.rerun()

                st.markdown("---")
                st.markdown("#### Upload / Change Clan Logos")
                logo_cols = st.columns(min(len(current_clans), 4))
                for idx, cname in enumerate(current_clans):
                    with logo_cols[idx % 4]:
                        st.markdown(f'<div style="display:flex;align-items:center;gap:8px;margin-bottom:6px;">{get_clan_logo_html(cname, size=32)}<span><strong>{cname}</strong></span></div>', unsafe_allow_html=True)
                        up_logo = st.file_uploader(
                            f"Logo for {cname}",
                            type=["png", "jpg", "jpeg", "webp", "svg"],
                            key=f"logo_up_{idx}",
                            label_visibility="collapsed"
                        )
                        if up_logo is not None:
                            save_clan_logo(cname, up_logo)
                            st.success(f"Logo updated for {cname}")
                            st.rerun()

        # --- SUBTAB 3: DIRECTORY & STATS ---
        with admin_sec_dir:
            st.markdown("#### Clan Directory & Department Distribution")
            db = st.session_state.db
            if "Clan" not in db.columns:
                st.info("No clan data available yet.")
            else:
                dept_col = None
                for c in db.columns:
                    if any(term in c.lower() for term in ["dept", "branch", "stream"]):
                        dept_col = c
                        break

                f1, f2, f3 = st.columns(3)
                with f1:
                    all_clans = ["All Clans"] + sorted(list(db["Clan"].dropna().unique()))
                    selected_clan = st.selectbox("Filter by Clan", options=all_clans)
                with f2:
                    if dept_col:
                        all_depts = ["All Departments"] + sorted(list(db[dept_col].dropna().unique()))
                        selected_dept = st.selectbox("Filter by Department", options=all_depts)
                    else:
                        selected_dept = "All Departments"
                with f3:
                    search_query = st.text_input("Filter by Name / Enrollment", "")

                filtered_df = db.copy()
                if selected_clan != "All Clans":
                    filtered_df = filtered_df[filtered_df["Clan"] == selected_clan]
                if dept_col and selected_dept != "All Departments":
                    filtered_df = filtered_df[filtered_df[dept_col] == selected_dept]
                if search_query:
                    q = search_query.strip().lower()
                    mask = filtered_df.astype(str).apply(lambda row: row.str.lower().str.contains(q, na=False)).any(axis=1)
                    filtered_df = filtered_df[mask]

                st.write(f"Showing **{len(filtered_df)}** of **{len(db)}** students:")
                st.dataframe(filtered_df, use_container_width=True, hide_index=True)

                if dept_col:
                    st.markdown("#### Visual Breakdown (Department x Clan)")
                    dept_chart_data = pd.crosstab(db[dept_col], db["Clan"])
                    st.bar_chart(dept_chart_data)

        # --- SUBTAB 4: ADMIN SECURITY (CHANGE PASSWORD) ---
        with admin_sec_pass:
            st.markdown("#### Change Admin Password")
            with st.form("change_password_form"):
                curr_pw = st.text_input("Current Password", type="password")
                new_pw = st.text_input("New Password", type="password")
                confirm_pw = st.text_input("Confirm New Password", type="password")
                if st.form_submit_button("Update Password", type="primary"):
                    if hash_password(curr_pw) != admin_cfg["password_hash"]:
                        st.error("Current password is incorrect.")
                    elif len(new_pw) < 6:
                        st.warning("New password must be at least 6 characters long.")
                    elif new_pw != confirm_pw:
                        st.error("New passwords do not match.")
                    else:
                        save_admin_config(admin_cfg["username"], new_pw)
                        st.success("Admin password updated successfully.")

logo_html = ""
logo_path = os.path.join(os.path.dirname(__file__), "assets", "siasys_logo.webp")
if os.path.exists(logo_path):
    with open(logo_path, "rb") as f:
        b64_logo = base64.b64encode(f.read()).decode("utf-8")
    logo_html = f'<a href="https://www.siasys.tech/" target="_blank" rel="noopener noreferrer" style="text-decoration:none;"><span style="display:inline-flex;align-items:center;background:#09090B;padding:4px 10px;border-radius:8px;"><img src="data:image/webp;base64,{b64_logo}" alt="SIASYS" style="height:18px;width:auto;display:block;"></span></a>'

st.markdown(f'<div style="margin-top: 3rem; padding: 1rem 1.5rem; background: rgba(255, 255, 255, 0.45); backdrop-filter: blur(14px); -webkit-backdrop-filter: blur(14px); border: 1px solid rgba(255, 255, 255, 0.6); border-radius: 14px; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px; color: #09090B; font-size: 0.85rem; font-weight: 500;"><span>Developed by Final Year Seniors (Chinmay, Nitin)</span><span style="display:inline-flex;align-items:center;gap:10px;"><span>Powered by Seasys Telecommunication, Khargone</span>{logo_html}</span></div>', unsafe_allow_html=True)
