import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# 1. Page Configuration
st.set_page_config(
    page_title="University Enrollment & Academic Performance BI",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 2. Custom CSS for Polished Executive UI
st.markdown("""
<style>
    .stApp { background-color: #F8FAFC; }
    .block-container { padding-top: 1.8rem; padding-bottom: 2.5rem; }
    div[data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 16px 20px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.04);
    }
    div[data-testid="stMetricLabel"] {
        font-size: 0.78rem;
        font-weight: 700;
        color: #64748B;
        text-transform: uppercase;
        letter-spacing: 0.04em;
    }
    div[data-testid="stMetricValue"] {
        font-size: 1.7rem;
        font-weight: 700;
        color: #0F172A;
    }
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 10px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.04);
    }
    section[data-testid="stSidebar"] {
        background-color: #FFFFFF;
        border-right: 1px solid #E2E8F0;
    }
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

# 3. Simulated Star Schema Dataset (Fact_Enrollment + Dimensions)
@st.cache_data
def load_bi_warehouse():
    programs = [
        ("BSIT", "BS Information Technology", "Computing Studies"),
        ("BSCS", "BS Computer Science", "Computing Studies"),
        ("BSN", "BS Nursing", "Health Sciences"),
        ("BSBA", "BS Business Administration", "Business & Accountancy"),
        ("BSCE", "BS Civil Engineering", "Engineering & Architecture"),
    ]
    years = ["2022-2023", "2023-2024", "2024-2025", "2025-2026", "2026-2027"]
    semesters = ["1st Semester", "2nd Semester", "Summer"]
    year_levels = ["1st Year", "2nd Year", "3rd Year", "4th Year"]

    base_counts = {
        "BSIT": [360, 295, 255, 230],
        "BSCS": [210, 175, 150, 135],
        "BSN":  [340, 285, 245, 220],
        "BSBA": [265, 225, 195, 175],
        "BSCE": [195, 165, 145, 130],
    }
    base_gwa = {"BSIT": 1.85, "BSCS": 1.72, "BSN": 1.68, "BSBA": 1.92, "BSCE": 1.98}
    base_ret = {"BSIT": 93.2, "BSCS": 94.8, "BSN": 96.1, "BSBA": 91.5, "BSCE": 89.4}
    yr_mult  = {"2022-2023": 0.78, "2023-2024": 0.84, "2024-2025": 0.90, "2025-2026": 0.94, "2026-2027": 1.00}
    sem_mult = {"1st Semester": 1.00, "2nd Semester": 0.92, "Summer": 0.34}

    rows = []
    for y in years:
        for s in semesters:
            for code, pname, college in programs:
                for idx, yl in enumerate(year_levels):
                    count = round(base_counts[code][idx] * yr_mult[y] * sem_mult[s])
                    gwa = round(base_gwa[code] + (idx * 0.03) - (years.index(y) * 0.01), 2)
                    ret = round(min(98.5, base_ret[code] + (years.index(y) * 0.35) - (idx * 0.4)), 1)
                    rows.append({
                        "Academic_Year": y,
                        "Semester": s,
                        "Program_ID": code,
                        "Program_Name": pname,
                        "College": college,
                        "Year_Level": yl,
                        "Enrollment_Count": count,
                        "Avg_GWA": gwa,
                        "Retention_Rate": ret
                    })
    return pd.DataFrame(rows)

df = load_bi_warehouse()

COLLEGE_COLORS = {
    "Computing Studies": "#6366F1",          # Indigo
    "Health Sciences": "#10B981",            # Emerald
    "Business & Accountancy": "#F59E0B",     # Amber
    "Engineering & Architecture": "#F43F5E"  # Rose
}

# 4. Sidebar Warehouse Slicers
with st.sidebar:
    st.markdown("### 🎓 University BI Portal")
    st.caption("Business Intelligence Solution Development")
    st.divider()
    sel_year = st.selectbox(
        "Academic Year (Dim_Academic_Year)",
        options=sorted(df["Academic_Year"].unique(), reverse=True),
        index=0
    )
    sel_sem = st.selectbox(
        "Semester (Dim_Semester)",
        options=["1st Semester", "2nd Semester", "Summer"],
        index=0
    )
    sel_progs = st.multiselect(
        "Programs (Dim_Program)",
        options=df["Program_ID"].unique(),
        default=df["Program_ID"].unique()
    )
    st.divider()
    st.markdown(
        "**College Color Legend**\n"
        "- 🟣 Computing Studies (BSIT, BSCS)\n"
        "- 🟢 Health Sciences (BSN)\n"
        "- 🟠 Business & Accountancy (BSBA)\n"
        "- 🔴 Engineering & Architecture (BSCE)"
    )

# 5. Header Banner
st.markdown("## 🎓 University Enrollment & Academic Performance BI")
st.caption("Enterprise BI Deliverable — Requirements Analysis, Star Schema Data Warehouse, Implementation Plan & Interactive Analytics")

# 6. Navigation Tabs
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊 Live BI Dashboard (Ex 2.5)",
    "📋 Ex 1: Requirements Analysis",
    "🏗️ Ex 2: Architecture & Star Schema",
    "📅 Ex 3: Implementation Plan",
    "📝 Section 6: Assessment (1–10)"
])

# ==========================================
# TAB 1: LIVE BI PROTOTYPE DASHBOARD
# ==========================================
with tab1:
    filtered = df[
        (df["Academic_Year"] == sel_year) &
        (df["Semester"] == sel_sem) &
        (df["Program_ID"].isin(sel_progs))
    ]

    if filtered.empty:
        st.warning("Select at least one academic program in the sidebar to view analytics.")
    else:
        total_enr = int(filtered["Enrollment_Count"].sum())
        avg_gwa = filtered["Avg_GWA"].mean()
        avg_ret = filtered["Retention_Rate"].mean()

        # YoY Growth calculation
        years_sorted = sorted(df["Academic_Year"].unique())
        curr_idx = years_sorted.index(sel_year)
        if curr_idx > 0:
            prev_yr = years_sorted[curr_idx - 1]
            prev_enr = df[
                (df["Academic_Year"] == prev_yr) &
                (df["Semester"] == sel_sem) &
                (df["Program_ID"].isin(sel_progs))
            ]["Enrollment_Count"].sum()
            yoy_growth = ((total_enr - prev_enr) / prev_enr * 100) if prev_enr > 0 else 0.0
            yoy_label = f"{yoy_growth:+.1f}% vs {prev_yr}"
        else:
            yoy_growth = 0.0
            yoy_label = "Baseline Year"

        prog_grp = filtered.groupby(["Program_ID", "Program_Name", "College"], as_index=False).agg(
            Enrollment_Count=("Enrollment_Count", "sum"),
            Avg_GWA=("Avg_GWA", "mean"),
            Retention_Rate=("Retention_Rate", "mean")
        )
        top_prog = prog_grp.loc[prog_grp["Enrollment_Count"].idxmax()]

        # KPI Cards
        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Total Enrollment", f"{total_enr:,}", f"{sel_year} • {sel_sem}")
        k2.metric("YoY Enrollment Growth", f"{yoy_growth:+.1f}%", yoy_label)
        k3.metric("Avg GWA / Retention", f"{avg_gwa:.2f} / {avg_ret:.1f}%", "1.00 = Highest GWA")
        k4.metric("Leading Program", top_prog["Program_ID"], f"{int(top_prog['Enrollment_Count']):,} students")

        st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)

        # Row 1: Program Bar Chart & Cohort Donut Chart
        c1, c2 = st.columns([1.3, 1], gap="medium")

        with c1:
            with st.container(border=True):
                st.markdown("#### Enrollment Headcount by Program")
                st.caption("Colored by College • Sorted highest to lowest")
                prog_sorted = prog_grp.sort_values("Enrollment_Count", ascending=True)
                fig_bar = px.bar(
                    prog_sorted,
                    x="Enrollment_Count",
                    y="Program_Name",
                    color="College",
                    color_discrete_map=COLLEGE_COLORS,
                    orientation="h",
                    text="Enrollment_Count",
                    hover_data={"Avg_GWA": ":.2f", "Retention_Rate": ":.1f"}
                )
                fig_bar.update_traces(texttemplate="%{text:,}", textposition="outside", cliponaxis=False)
                fig_bar.update_layout(
                    height=350,
                    margin=dict(l=10, r=50, t=10, b=10),
                    plot_bgcolor="rgba(0,0,0,0)",
                    paper_bgcolor="rgba(0,0,0,0)",
                    xaxis=dict(showgrid=True, gridcolor="#F1F5F9", title="", range=[0, prog_sorted["Enrollment_Count"].max() * 1.2]),
                    yaxis=dict(title=""),
                    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, title="")
                )
                st.plotly_chart(fig_bar, use_container_width=True)

        with c2:
            with st.container(border=True):
                st.markdown("#### Enrollment Share by Year Level")
                st.caption("Cohort distribution across 1st to 4th Year")
                yl_grp = filtered.groupby("Year_Level", as_index=False)["Enrollment_Count"].sum()
                fig_pie = px.pie(
                    yl_grp,
                    names="Year_Level",
                    values="Enrollment_Count",
                    hole=0.52,
                    color_discrete_sequence=["#6366F1", "#10B981", "#F59E0B", "#94A3B8"]
                )
                fig_pie.update_traces(
                    textposition="inside",
                    textinfo="percent+label",
                    marker=dict(line=dict(color="#FFFFFF", width=2.5))
                )
                fig_pie.update_layout(
                    height=350,
                    margin=dict(l=10, r=10, t=20, b=10),
                    paper_bgcolor="rgba(0,0,0,0)",
                    showlegend=False,
                    annotations=[dict(
                        text=f"<b>{total_enr:,}</b><br><span style='font-size:11px;color:#64748B'>Students</span>",
                        x=0.5, y=0.5, font_size=16, showarrow=False
                    )]
                )
                st.plotly_chart(fig_pie, use_container_width=True)

        st.markdown("<div style='height: 8px;'></div>", unsafe_allow_html=True)

        # Row 2: Multi-Year Trend & GWA vs Retention Scatter
        c3, c4 = st.columns([1.3, 1], gap="medium")

        with c3:
            with st.container(border=True):
                st.markdown("#### 5-Year Enrollment Trend (Selected Programs)")
                st.caption(f"Historical headcount across academic years ({sel_sem})")
                trend_df = df[
                    (df["Semester"] == sel_sem) &
                    (df["Program_ID"].isin(sel_progs))
                ].groupby(["Academic_Year", "Program_ID"], as_index=False)["Enrollment_Count"].sum()

                fig_line = px.line(
                    trend_df,
                    x="Academic_Year",
                    y="Enrollment_Count",
                    color="Program_ID",
                    markers=True,
                    color_discrete_sequence=["#6366F1", "#10B981", "#F59E0B", "#F43F5E", "#0EA5E9"]
                )
                fig_line.update_layout(
                    height=330,
                    margin=dict(l=10, r=20, t=20, b=10),
                    plot_bgcolor="rgba(0,0,0,0)",
                    paper_bgcolor="rgba(0,0,0,0)",
                    xaxis=dict(title="", showgrid=False),
                    yaxis=dict(title="Enrolled Students", showgrid=True, gridcolor="#F1F5F9"),
                    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, title="")
                )
                st.plotly_chart(fig_line, use_container_width=True)

        with c4:
            with st.container(border=True):
                st.markdown("#### Academic Performance: GWA vs. Retention")
                st.caption("Lower GWA (closer to 1.00) correlates with higher retention")
                fig_scat = px.scatter(
                    prog_grp,
                    x="Avg_GWA",
                    y="Retention_Rate",
                    size="Enrollment_Count",
                    color="College",
                    color_discrete_map=COLLEGE_COLORS,
                    text="Program_ID",
                    size_max=30,
                    hover_name="Program_Name"
                )
                fig_scat.update_traces(textposition="top center")
                fig_scat.update_layout(
                    height=330,
                    margin=dict(l=10, r=20, t=20, b=10),
                    plot_bgcolor="rgba(0,0,0,0)",
                    paper_bgcolor="rgba(0,0,0,0)",
                    xaxis=dict(title="Average GWA (1.00 = Highest)", autorange="reversed", showgrid=True, gridcolor="#F1F5F9"),
                    yaxis=dict(title="Retention Rate (%)", showgrid=True, gridcolor="#F1F5F9", range=[86, 99]),
                    showlegend=False
                )
                st.plotly_chart(fig_scat, use_container_width=True)

        # Fact_Enrollment Warehouse Summary Table
        with st.container(border=True):
            st.markdown("#### 📋 Program Performance Summary (`Fact_Enrollment` + Dimensions)")
            st.dataframe(
                prog_grp.sort_values("Enrollment_Count", ascending=False),
                use_container_width=True,
                hide_index=True,
                column_config={
                    "Program_ID": "Code",
                    "Program_Name": "Academic Program",
                    "Enrollment_Count": st.column_config.NumberColumn("Enrolled Students", format="%d"),
                    "Avg_GWA": st.column_config.NumberColumn("Avg GWA", format="%.2f"),
                    "Retention_Rate": st.column_config.ProgressColumn("Retention Rate", format="%.1f%%", min_value=0, max_value=100)
                }
            )

# ==========================================
# TAB 2: EXERCISE 1 - REQUIREMENTS ANALYSIS
# ==========================================
with tab2:
    with st.container(border=True):
        st.markdown("### Exercise 1: BI Requirements Analysis — University Enrollment Management")
        col_a, col_b = st.columns(2)
        with col_a:
            st.markdown("#### 1. Key Stakeholders (6 Identified)")
            st.markdown("""
            1. **University President & VP for Academic Affairs:** Strategic enrollment growth, program viability, and accreditation reporting.
            2. **University Registrar:** Official headcount verification, retention/dropout tracking, and CHED compliance reporting.
            3. **College Deans & Department Chairs:** Program-level capacity planning, faculty load allocation, and GWA monitoring.
            4. **Admissions & Scholarship Office:** Applicant-to-enrollee conversion rates and scholarship retention compliance.
            5. **Finance & Budgeting Office:** Tuition revenue forecasting based on enrolled credit units per semester.
            6. **IT & Institutional Research (IR) Team:** ETL pipeline maintenance, data warehouse governance, and role-based access security.
            """)
        with col_b:
            st.markdown("#### 2. Key Business Questions (6 Identified)")
            st.markdown("""
            1. How does total student enrollment trend across academic years and semesters by program and college?
            2. Which academic programs experience the highest year-over-year growth or steepest attrition?
            3. What is the freshman-to-sophomore retention rate and graduation rate per degree program?
            4. How do average GWA and course failure rates vary across year levels and semesters?
            5. What is the demographic and geographic distribution of incoming freshmen?
            6. Which colleges require additional faculty or classroom capacity based on enrollment projections?
            """)

        st.divider()
        col_c, col_d = st.columns(2)
        with col_c:
            st.markdown("#### 3. Functional Requirements")
            st.markdown("""
            - **Interactive Slicers:** Filter dashboards by Academic Year, Semester, College, Program, and Year Level.
            - **Automated Scheduled ETL:** Nightly refresh during enrollment periods and end-of-term grade finalization.
            - **Drill-Down Capability:** Navigate from University-wide KPIs → College → Program → Student Cohort.
            - **Role-Based Access Control (RBAC):** Deans view their own college; Registrar & Executive Leadership view all units; PII masked for general analysts.
            - **Export & Regulatory Reporting:** One-click CSV/PDF export formatted for CHED and executive board reviews.
            """)
        with col_d:
            st.markdown("#### 4. Required Data Sources")
            st.markdown("""
            - **Student Information System (SIS):** Student demographics, admission status, program major, year level.
            - **Learning Management / Grading System (LMS):** Course grades, GWA, academic standing, probation flags.
            - **Admissions & Recruitment Portal:** Applicant counts, entrance exam scores, feeder schools.
            - **Finance / Accounting ERP:** Enrollment validation status (paid/scholars vs. unpaid/dropped).
            - **HR / Faculty Scheduling System:** Faculty headcount and section capacity per program.
            """)

        st.divider()
        st.markdown("#### 5. BI Requirements Specification Table")
        req_df = pd.DataFrame([
            {"Req ID": "REQ-01", "Stakeholder": "VP Academic Affairs", "Business Requirement": "Monitor multi-year enrollment growth across colleges", "Functional Specification": "Interactive time-series line/bar charts with YoY % variance KPI cards", "Data Source": "SIS Enrollment Records", "Priority": "High"},
            {"Req ID": "REQ-02", "Stakeholder": "University Registrar", "Business Requirement": "Track student retention, dropouts, and cohort progression", "Functional Specification": "Cohort funnel & retention rate matrix segmented by program & year level", "Data Source": "SIS + Grading System", "Priority": "High"},
            {"Req ID": "REQ-03", "Stakeholder": "College Deans", "Business Requirement": "Identify courses/programs with declining GWA or high failure rates", "Functional Specification": "GWA distribution & failure-rate alert table with drill-down filters", "Data Source": "LMS / Grading DB", "Priority": "High"},
            {"Req ID": "REQ-04", "Stakeholder": "Admissions Office", "Business Requirement": "Evaluate applicant-to-enrolled conversion per academic year", "Functional Specification": "Conversion funnel chart comparing applicants vs. officially enrolled", "Data Source": "Admissions Portal + SIS", "Priority": "Medium"},
            {"Req ID": "REQ-05", "Stakeholder": "Finance Office", "Business Requirement": "Project tuition revenue from enrolled units and scholarships", "Functional Specification": "Weighted unit-load calculator segmented by regular vs. scholar status", "Data Source": "SIS + Finance ERP", "Priority": "Medium"},
            {"Req ID": "REQ-06", "Stakeholder": "IT / Data Governance", "Business Requirement": "Protect student privacy and comply with Data Privacy Act", "Functional Specification": "Row-level security (RLS) by college + anonymized Student_ID hashing", "Data Source": "Active Directory / IAM", "Priority": "High"},
        ])
        st.dataframe(req_df, use_container_width=True, hide_index=True)

# ==========================================
# TAB 3: EXERCISE 2 - ARCHITECTURE & STAR SCHEMA
# ==========================================
with tab3:
    with st.container(border=True):
        st.markdown("### Exercise 2: BI Solution Design — Architecture, ETL & Star Schema")
        st.markdown("#### 1 & 2. End-to-End BI Architecture & ETL Pipeline")
        e1, e2, e3, e4 = st.columns(4)
        with e1:
            st.info("**Layer 1: Data Sources**\n\n- SIS Database (PostgreSQL)\n- LMS / Grades DB (MySQL)\n- Admissions Portal (CSV/API)\n- Finance ERP (SQL Server)")
        with e2:
            st.warning("**Layer 2: ETL Staging**\n\n- **Extract:** Incremental CDC pull\n- **Transform:** Deduplicate IDs, standardize program codes, compute GWA & retention flags\n- **Load:** Upsert into Warehouse")
        with e3:
            st.success("**Layer 3: Data Warehouse**\n\n- Star Schema Dimensional Model\n- Central `Fact_Enrollment`\n- 4 Conformed Dimension Tables\n- Indexed for OLAP queries")
        with e4:
            st.info("**Layer 4: BI Presentation**\n\n- Interactive Streamlit / Power BI\n- Executive KPI Scorecards\n- Role-Based Access Control\n- Automated CHED Exports")

        st.divider()
        st.markdown("#### 3. Star Schema Data Model (`Fact_Enrollment` + 4 Dimension Tables)")
        s_left, s_mid, s_right = st.columns([1, 1.2, 1])

        with s_left:
            st.markdown("""
            **`Dim_Student` (Dimension)**
            - `Student_ID` *(PK)*
            - `Gender`
            - `Age_Group`
            - `Region_City`
            - `Year_Level` (1st–4th)
            - `Admission_Type` (New/Transferee)
            - `Scholarship_Status`
            """)
            st.markdown("---")
            st.markdown("""
            **`Dim_Semester` (Dimension)**
            - `Semester_ID` *(PK)*
            - `Semester_Name` (1st, 2nd, Summer)
            - `Semester_Order` (1, 2, 3)
            - `Start_Date` / `End_Date`
            """)

        with s_mid:
            st.success("""
            **⭐ `Fact_Enrollment` (Central Fact Table)**
            - `Enrollment_Key` *(PK)*
            - `Student_ID` *(FK → Dim_Student)*
            - `Program_ID` *(FK → Dim_Program)*
            - `Semester_ID` *(FK → Dim_Semester)*
            - `Academic_Year` *(FK → Dim_Academic_Year)*
            ---
            **Numeric Measures:**
            - `Enrollment_Count` (Additive: `1` per valid record)
            - `Units_Enrolled` (Additive)
            - `Term_GWA` (Semi-Additive / Averaged)
            - `Is_Retained` (Binary Flag: `1` or `0`)
            """)

        with s_right:
            st.markdown("""
            **`Dim_Program` (Dimension)**
            - `Program_ID` *(PK)*
            - `Program_Code` (BSIT, BSCS, etc.)
            - `Program_Name`
            - `College_Department`
            - `Degree_Level` (Undergraduate)
            - `Accreditation_Level`
            """)
            st.markdown("---")
            st.markdown("""
            **`Dim_Academic_Year` (Dimension)**
            - `Academic_Year` *(PK, e.g., 2026-2027)*
            - `Start_Calendar_Year`
            - `End_Calendar_Year`
            - `Is_Current_AY` (Boolean)
            """)

        st.divider()
        st.markdown("#### 4. Core Key Performance Indicators (KPIs)")
        kpi_df = pd.DataFrame([
            {"KPI Name": "Total Official Enrollment", "Formula / Definition": "SUM(Enrollment_Count) for validated enrollees", "Target / Benchmark": "+5.0% YoY Growth"},
            {"KPI Name": "Year-over-Year (YoY) Growth Rate", "Formula / Definition": "((Current_AY - Prior_AY) / Prior_AY) × 100", "Target / Benchmark": "≥ +5.0% annually"},
            {"KPI Name": "Student Retention Rate", "Formula / Definition": "(SUM(Is_Retained) / Prior_Term_Enrollment) × 100", "Target / Benchmark": "≥ 92.0% university-wide"},
            {"KPI Name": "Mean General Weighted Average (GWA)", "Formula / Definition": "AVG(Term_GWA) weighted by Units_Enrolled", "Target / Benchmark": "≤ 2.00 (Philippine 1.0–5.0 scale)"},
            {"KPI Name": "Program Capacity Utilization", "Formula / Definition": "(Enrolled_Students / Max_Program_Quota) × 100", "Target / Benchmark": "85% – 95% optimal range"},
        ])
        st.dataframe(kpi_df, use_container_width=True, hide_index=True)

# ==========================================
# TAB 4: EXERCISE 3 - IMPLEMENTATION PLAN
# ==========================================
with tab4:
    with st.container(border=True):
        st.markdown("### Exercise 3: BI Implementation Plan (12-Week Rollout)")

        st.markdown("#### 1. Implementation Timeline")
        time_df = pd.DataFrame([
            {"Phase": "Phase 1: Discovery & Requirements Sign-Off", "Duration": "Weeks 1 – 2", "Key Deliverables": "Stakeholder interviews, KPI definitions, data dictionary, requirements sign-off"},
            {"Phase": "Phase 2: Data Warehouse & Star Schema Build", "Duration": "Weeks 3 – 4", "Key Deliverables": "Provision PostgreSQL warehouse, create Fact_Enrollment & 4 Dimension tables"},
            {"Phase": "Phase 3: ETL Pipeline & Data Cleansing", "Duration": "Weeks 5 – 7", "Key Deliverables": "Python/Airflow ETL scripts, SIS/LMS integration, historical data backfill (5 yrs)"},
            {"Phase": "Phase 4: BI Dashboard & RBAC Development", "Duration": "Weeks 8 – 9", "Key Deliverables": "Interactive executive & dean dashboards, row-level security, export templates"},
            {"Phase": "Phase 5: Testing, UAT & Security Audit", "Duration": "Weeks 10 – 11", "Key Deliverables": "Data reconciliation vs. Registrar reports, load testing, UAT sign-off"},
            {"Phase": "Phase 6: Production Launch & Training", "Duration": "Week 12", "Key Deliverables": "Production deployment, user manuals, training workshops for Deans & Registrar"},
        ])
        st.dataframe(time_df, use_container_width=True, hide_index=True)

        col_hw, col_tm = st.columns(2)
        with col_hw:
            st.markdown("#### 2. Required Software & Hardware")
            st.markdown("""
            - **Data Warehouse & Staging:** PostgreSQL 16 (Cloud VM: 8 vCPU, 32 GB RAM, 500 GB NVMe SSD).
            - **ETL & Orchestration:** Python (`pandas`, `SQLAlchemy`), Apache Airflow / Prefect for scheduled jobs.
            - **BI Visualization Layer:** Streamlit Community Cloud / Enterprise or Power BI Pro.
            - **Version Control & Security:** GitHub Enterprise, SSL/TLS encryption, University SSO / OAuth2.
            """)
        with col_tm:
            st.markdown("#### 3. Project Team Responsibilities")
            st.markdown("""
            - **Project Sponsor (VPAA):** Budget approval, cross-department alignment, executive sign-off.
            - **BI Project Manager:** Timeline governance, sprint tracking, stakeholder communication.
            - **Data Engineer:** Star Schema DDL, ETL pipelines, automated data quality checks.
            - **BI Developer / Analyst:** Dashboard UX design, KPI DAX/SQL logic, user documentation.
            - **Registrar & IT Security Lead:** Ground-truth data validation, RBAC & Data Privacy compliance.
            """)

        st.divider()
        col_rk, col_ts = st.columns(2)
        with col_rk:
            st.markdown("#### 4. Implementation Risks & Mitigation")
            st.markdown("""
            - **Inconsistent Legacy SIS Records:** *Mitigation:* Implement automated validation rules, null-handling defaults, and pre-load profiling scripts.
            - **Scope Creep from Stakeholders:** *Mitigation:* Freeze Phase 1 baseline requirements and log new requests for Phase 2 backlog.
            - **Student Data Privacy Breaches:** *Mitigation:* Hash student PII, enforce HTTPS, and restrict views by college role.
            - **Low User Adoption by Deans:** *Mitigation:* Co-design prototypes early and run hands-on training sessions before launch.
            """)
        with col_ts:
            st.markdown("#### 5. Testing & Evaluation Procedures")
            st.markdown("""
            - **ETL Unit & Reconciliation Testing:** Verify 100% row-count and headcount parity between SIS source tables and `Fact_Enrollment`.
            - **Performance & Load Testing:** Ensure all dashboard filters render in `< 2.5 seconds` with 50+ concurrent users.
            - **Security & RBAC Penetration Test:** Confirm College Deans cannot query records outside their assigned department.
            - **User Acceptance Testing (UAT):** Formal sign-off checklist completed by Registrar, Admissions, and 3 College Deans.
            """)

# ==========================================
# TAB 5: SECTION 6 - ASSESSMENT QUESTIONS
# ==========================================
with tab5:
    with st.container(border=True):
        st.markdown("### Section 6: Assessment — BI Solution Development (Questions 1–10)")
        qas = [
            ("1. What is the purpose of requirements analysis in BI development?",
             "Requirements analysis aligns the technical BI solution with organizational goals by identifying stakeholders, defining critical business questions, establishing measurable KPIs, and mapping required data sources before development begins—preventing costly rework and unused dashboards."),
            ("2. Differentiate business requirements from functional requirements.",
             "**Business requirements** describe *what* the organization wants to achieve and the decisions leaders need to make (e.g., *'Track student retention across programs to reduce attrition'*). **Functional requirements** specify *how* the BI system must behave technically to support those goals (e.g., *'Provide semester drill-down filters, nightly ETL refreshes, and role-based access control'*)."),
            ("3. What is the importance of ETL in BI solution design?",
             "**ETL (Extract, Transform, Load)** extracts raw data from disparate operational systems (SIS, LMS, Finance), cleanses inconsistencies, resolves duplicate records, applies business rules, and loads standardized data into the data warehouse—ensuring a single source of truth."),
            ("4. Differentiate a Fact Table from a Dimension Table.",
             "A **Fact Table** (`Fact_Enrollment`) stores quantitative, numeric measurements or events (such as `Enrollment_Count`, `Units_Enrolled`, `Term_GWA`) along with foreign keys. A **Dimension Table** (`Dim_Student`, `Dim_Program`) stores descriptive attributes and context used to filter, group, and label those measurements."),
            ("5. Why is data modeling important in BI?",
             "Dimensional data modeling (such as a Star Schema) organizes data for fast analytical querying (OLAP), simplifies complex joins, enforces consistent KPI definitions across departments, and enables intuitive slicing and dicing in BI tools."),
            ("6. What are the major phases of BI implementation?",
             "The major phases are: **(1) Requirements Analysis & Planning**, **(2) Data Warehouse & Dimensional Modeling**, **(3) ETL Development & Data Integration**, **(4) BI Dashboard & Report Development**, **(5) Testing, Data Reconciliation & UAT**, and **(6) Deployment, Training & Maintenance**."),
            ("7. Why should BI dashboards be designed according to stakeholder requirements?",
             "Different stakeholders make different decisions at different levels of granularity—executives need high-level trend KPIs, while college deans need program-level GWA and retention breakdowns. Tailoring dashboards ensures clarity, prevents information overload, and drives user adoption."),
            ("8. How can data quality affect business decision-making?",
             "Poor data quality (duplicate student IDs, missing grades, or outdated enrollment statuses) leads to inaccurate KPIs, flawed forecasts, misallocated budgets, and loss of trust in the BI system ('garbage in, garbage out')."),
            ("9. What security measures should be considered when implementing a BI solution?",
             "Key measures include **Role-Based Access Control (RBAC)** and Row-Level Security (RLS), encryption in transit (TLS/HTTPS) and at rest, PII masking/anonymization for student records, Multi-Factor Authentication (MFA), and audit logging."),
            ("10. How can an organization evaluate the success of its BI solution?",
             "Success is evaluated through **user adoption metrics** (active weekly users), **data accuracy and SLA compliance** (timely ETL refreshes matching official records), **query/dashboard load performance**, and **measurable business impact** (faster reporting cycles and improved student retention outcomes).")
        ]
        for q, a in qas:
            with st.expander(q, expanded=True):
                st.markdown(a)
