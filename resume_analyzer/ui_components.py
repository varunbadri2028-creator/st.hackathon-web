"""iOS-inspired design tokens, frosted CSS theme, and SVG/HTML components."""

from __future__ import annotations

SAMPLE_RESUME = """Alex Rivera
Data Scientist & Python Developer
Bengaluru, India | alex.rivera@example.com

PROFESSIONAL SUMMARY
Analytical developer with hands-on experience in Python, SQL, Pandas, and Scikit-learn.
Builds clean data pipelines and evaluates machine learning models using reproducible notebooks.

CORE SKILLS
Python | SQL | Pandas | Scikit-learn | Statistics | Matplotlib | Docker | Git

EXPERIENCE
Junior Data Analyst | Insight Labs | Jan 2025 - Mar 2026
Built ETL scripts in Python and SQL to clean and analyze customer churn datasets.
Created exploratory analysis notebooks and Matplotlib dashboards for stakeholders.
Containerized preprocessing workflows using Docker.

PROJECTS
Customer Churn Prediction | Python, Scikit-learn
Compared logistic regression and random forest pipelines with holdout validation."""

SAMPLE_JD = """Target Role: Machine Learning Engineer
Required Skills: Python, SQL, Pandas, Scikit-learn, Statistics, Docker, Kubernetes, AWS, Terraform, MLOps."""


def score_color(pct: float, dark_mode: bool = False) -> str:
    """Return crisp Black & White iOS monochrome tone for a percentage."""
    if dark_mode:
        if pct >= 80:
            return "#FFFFFF"
        if pct >= 60:
            return "#D1D1D6"
        if pct >= 40:
            return "#8E8E93"
        return "#636366"
    else:
        if pct >= 80:
            return "#000000"
        if pct >= 60:
            return "#3A3A3C"
        if pct >= 40:
            return "#6E6E73"
        return "#AEAEB2"


def get_ios_css(dark_mode: bool = False) -> str:
    """Return complete Black & White iOS Light/Dark Mode CSS design system."""
    if dark_mode:
        canvas = "#000000"
        surface = "rgba(22, 22, 24, 0.88)"
        surface_solid = "#161618"
        surface_muted = "rgba(255, 255, 255, 0.09)"
        ink = "#FFFFFF"
        body = "#E5E5EA"
        secondary = "#AEAEB2"
        muted = "#8E8E93"
        border = "rgba(255, 255, 255, 0.14)"
        accent = "#FFFFFF"
        accent_fg = "#000000"
        accent_soft = "rgba(255, 255, 255, 0.14)"
        green = "#FFFFFF"
        orange = "#D1D1D6"
        red = "#8E8E93"
        indigo = "#AEAEB2"
        shadow = "0 8px 28px rgba(0, 0, 0, 0.55)"
        tab_active_bg = "#FFFFFF"
        tab_active_fg = "#000000"
        header_bg = "rgba(0, 0, 0, 0.82)"
    else:
        canvas = "#F7F7F7"
        surface = "rgba(255, 255, 255, 0.94)"
        surface_solid = "#FFFFFF"
        surface_muted = "rgba(0, 0, 0, 0.06)"
        ink = "#000000"
        body = "#1D1D1F"
        secondary = "#525252"
        muted = "#737373"
        border = "rgba(0, 0, 0, 0.10)"
        accent = "#000000"
        accent_fg = "#FFFFFF"
        accent_soft = "rgba(0, 0, 0, 0.08)"
        green = "#000000"
        orange = "#525252"
        red = "#737373"
        indigo = "#262626"
        shadow = "0 4px 20px rgba(0, 0, 0, 0.05), 0 1px 2px rgba(0, 0, 0, 0.04)"
        tab_active_bg = "#000000"
        tab_active_fg = "#FFFFFF"
        header_bg = "rgba(247, 247, 247, 0.82)"

    return f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

:root {{
    --ios-canvas: {canvas};
    --ios-surface: {surface};
    --ios-surface-solid: {surface_solid};
    --ios-muted-bg: {surface_muted};
    --ios-ink: {ink};
    --ios-body: {body};
    --ios-secondary: {secondary};
    --ios-muted: {muted};
    --ios-border: {border};
    --ios-accent: {accent};
    --ios-accent-fg: {accent_fg};
    --ios-accent-soft: {accent_soft};
    --ios-green: {green};
    --ios-orange: {orange};
    --ios-red: {red};
    --ios-indigo: {indigo};
    --ios-shadow: {shadow};
    --ios-ease: cubic-bezier(0.22, 1, 0.36, 1);
    --ios-font: -apple-system, BlinkMacSystemFont, "SF Pro Display", "SF Pro Text", "Inter", system-ui, sans-serif;
}}

@keyframes iosFadeUp {{
    from {{ opacity: 0; transform: translateY(10px); }}
    to {{ opacity: 1; transform: translateY(0); }}
}}

@keyframes iosPop {{
    0% {{ opacity: 0; transform: scale(0.92); }}
    100% {{ opacity: 1; transform: scale(1); }}
}}

@keyframes iosPulse {{
    0%, 100% {{ opacity: 1; transform: scale(1); }}
    50% {{ opacity: 0.4; transform: scale(0.85); }}
}}

@keyframes iosGrow {{
    from {{ width: 0%; }}
}}

@media (prefers-reduced-motion: reduce) {{
    *, *::before, *::after {{
        animation: none !important;
        transition: none !important;
    }}
}}

/* Global iOS font stack across text elements while preserving Material icons */
html, body, .stApp, button, input, textarea, select, h1, h2, h3, h4, h5, h6, p, label,
.stApp span:not([data-testid="stIconMaterial"]):not(.material-symbols-rounded):not([class*="Icon"]):not([aria-hidden="true"]),
.stApp div:not([data-testid="stIconMaterial"]) {{
    font-family: var(--ios-font) !important;
}}

/* Explicitly preserve Streamlit's Material Symbols icon font */
[data-testid="stIconMaterial"],
.material-symbols-rounded,
span[translate="no"] {{
    font-family: "Material Symbols Rounded" !important;
    font-feature-settings: "liga" 1 !important;
}}

.stApp {{
    background: var(--ios-canvas) !important;
    color: var(--ios-body) !important;
}}

/* Clean translucent Streamlit top bar so nothing clips */
header[data-testid="stHeader"] {{
    background: {header_bg} !important;
    backdrop-filter: blur(16px);
    -webkit-backdrop-filter: blur(16px);
    height: 3.25rem !important;
    border-bottom: 1px solid var(--ios-border);
}}

/* Push main content cleanly below Streamlit's fixed header */
.block-container,
[data-testid="stMainBlockContainer"] {{
    padding-top: 4.5rem !important;
    padding-bottom: 3rem !important;
    max-width: 1240px !important;
    animation: iosFadeUp 0.4s var(--ios-ease) both;
}}

/* Numeric stability */
.gauge-value, .bar-val, .tabular-nums {{
    font-variant-numeric: tabular-nums;
}}

/* Frosted Monochrome Top Pill Nav */
.ios-nav {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: var(--ios-surface);
    backdrop-filter: blur(20px) saturate(180%);
    -webkit-backdrop-filter: blur(20px) saturate(180%);
    border: 1px solid var(--ios-border);
    border-radius: 20px;
    padding: 12px 20px;
    box-shadow: var(--ios-shadow);
    animation: iosFadeUp 0.35s var(--ios-ease) both;
}}

.ios-brand {{
    display: flex;
    align-items: center;
    gap: 10px;
    font-weight: 600;
    font-size: 15px;
    color: var(--ios-ink);
    letter-spacing: -0.02em;
}}

.ios-app-icon {{
    width: 30px;
    height: 30px;
    border-radius: 9px;
    background: var(--ios-accent);
    color: var(--ios-accent-fg);
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-size: 12.5px;
    font-weight: 700;
    letter-spacing: -0.02em;
}}

.ios-nav-pills {{
    display: flex;
    align-items: center;
    gap: 6px;
    flex-wrap: wrap;
}}

.ios-nav-pill {{
    font-size: 12.5px;
    font-weight: 500;
    color: var(--ios-secondary) !important;
    background: var(--ios-muted-bg);
    padding: 5px 13px;
    border-radius: 9999px;
    text-decoration: none !important;
    transition: all 0.2s var(--ios-ease);
}}

.ios-nav-pill:hover {{
    color: var(--ios-ink) !important;
    background: var(--ios-accent-soft);
}}

.ios-nav-pill.active {{
    background: var(--ios-accent);
    color: var(--ios-accent-fg) !important;
}}

.ios-live-dot {{
    display: inline-block;
    width: 7px;
    height: 7px;
    border-radius: 9999px;
    background: var(--ios-ink);
    margin-right: 6px;
    animation: iosPulse 2s infinite;
}}

/* Section headers & display title */
.main-title {{
    font-size: 38px !important;
    font-weight: 700 !important;
    letter-spacing: -0.035em;
    color: var(--ios-ink) !important;
    margin: 18px 0 4px 0;
    line-height: 1.12;
    animation: iosFadeUp 0.45s var(--ios-ease) both;
}}

.subtitle {{
    font-size: 15px;
    color: var(--ios-secondary);
    margin-bottom: 24px;
    animation: iosFadeUp 0.5s var(--ios-ease) both;
}}

.ios-section-label {{
    font-size: 11px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: var(--ios-muted);
    margin: 16px 0 8px 4px;
}}

h1, h2, h3, h4 {{
    color: var(--ios-ink);
}}

/* Explicitly keep high-contrast foreground text inside primary buttons & active tabs */
.stButton > button[kind="primary"],
.stButton > button[kind="primary"] p,
.stButton > button[kind="primary"] span,
.stButton > button[kind="primary"] div {{
    color: var(--ios-accent-fg) !important;
}}

.stButton > button:not([kind="primary"]) p,
.stButton > button:not([kind="primary"]) span,
.stDownloadButton > button p,
.stDownloadButton > button span {{
    color: var(--ios-ink) !important;
}}

[data-testid="stTabs"] [role="tab"][aria-selected="true"],
[data-testid="stTabs"] [role="tab"][aria-selected="true"] p,
[data-testid="stTabs"] [role="tab"][aria-selected="true"] span {{
    color: {tab_active_fg} !important;
}}

[data-testid="stTabs"] [role="tab"][aria-selected="false"],
[data-testid="stTabs"] [role="tab"][aria-selected="false"] p,
[data-testid="stTabs"] [role="tab"][aria-selected="false"] span {{
    color: var(--ios-secondary) !important;
}}

/* Bento Frosted Cards */
.card, [data-testid="stVerticalBlockBorderWrapper"] {{
    background: var(--ios-surface) !important;
    backdrop-filter: blur(20px) saturate(180%);
    -webkit-backdrop-filter: blur(20px) saturate(180%);
    border: 1px solid var(--ios-border) !important;
    border-radius: 22px !important;
    padding: 18px 20px;
    margin-bottom: 14px;
    box-shadow: var(--ios-shadow) !important;
    transition: transform 0.22s var(--ios-ease), box-shadow 0.22s var(--ios-ease);
    animation: iosFadeUp 0.45s var(--ios-ease) both;
}}

.card:hover, [data-testid="stVerticalBlockBorderWrapper"]:hover {{
    transform: translateY(-2px);
}}

/* Gauge Card */
.gauge-card {{
    background: var(--ios-surface);
    backdrop-filter: blur(20px) saturate(180%);
    -webkit-backdrop-filter: blur(20px) saturate(180%);
    border: 1px solid var(--ios-border);
    border-radius: 22px;
    padding: 20px 16px 16px 16px;
    text-align: center;
    box-shadow: var(--ios-shadow);
    transition: transform 0.22s var(--ios-ease);
    animation: iosFadeUp 0.45s var(--ios-ease) both;
}}
.gauge-card:hover {{ transform: translateY(-2px); }}

.gauge-wrap {{
    position: relative;
    width: 136px;
    height: 136px;
    margin: 0 auto 8px auto;
}}

.gauge-svg {{
    width: 136px;
    height: 136px;
    transform: rotate(-90deg);
}}

.gauge-track {{
    fill: none;
    stroke: var(--ios-muted-bg);
    stroke-width: 12;
}}

.gauge-progress {{
    fill: none;
    stroke-width: 12;
    stroke-linecap: round;
    transition: stroke-dashoffset 0.85s var(--ios-ease), stroke 0.45s var(--ios-ease);
}}

.gauge-center {{
    position: absolute;
    inset: 0;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
}}

.gauge-value {{
    font-size: 27px;
    font-weight: 700;
    color: var(--ios-ink);
    line-height: 1.05;
    letter-spacing: -0.03em;
}}

.gauge-sub {{
    font-size: 11px;
    font-weight: 500;
    color: var(--ios-secondary);
    margin-top: 3px;
}}

.gauge-label {{
    font-size: 13px;
    font-weight: 600;
    color: var(--ios-ink);
}}

/* Horizontal Rounded Bar Graph */
.bar-graph-card {{
    background: var(--ios-surface);
    backdrop-filter: blur(20px) saturate(180%);
    -webkit-backdrop-filter: blur(20px) saturate(180%);
    border: 1px solid var(--ios-border);
    border-radius: 22px;
    padding: 18px 20px;
    margin: 14px 0 18px 0;
    box-shadow: var(--ios-shadow);
    animation: iosFadeUp 0.5s var(--ios-ease) both;
}}

.bar-row {{ margin-bottom: 12px; }}
.bar-row:last-child {{ margin-bottom: 0; }}

.bar-head {{
    display: flex;
    justify-content: space-between;
    font-size: 12.5px;
    font-weight: 500;
    color: var(--ios-secondary);
    margin-bottom: 6px;
}}

.bar-track {{
    width: 100%;
    height: 10px;
    background: var(--ios-muted-bg);
    border-radius: 9999px;
    overflow: hidden;
}}

.bar-fill {{
    height: 100%;
    border-radius: 9999px;
    animation: iosGrow 0.8s var(--ios-ease) both;
    transition: width 0.5s var(--ios-ease);
}}

/* Monochrome Skill Pills */
.pill-matched {{
    background: var(--ios-accent);
    color: var(--ios-accent-fg);
    padding: 5px 12px;
    border-radius: 9999px;
    font-size: 12px;
    font-weight: 500;
    display: inline-block;
    margin: 3px;
    border: 1px solid var(--ios-accent);
    animation: iosPop 0.28s var(--ios-ease) both;
}}

.pill-missing {{
    background: transparent;
    color: var(--ios-ink);
    padding: 5px 12px;
    border-radius: 9999px;
    font-size: 12px;
    font-weight: 500;
    display: inline-block;
    margin: 3px;
    border: 1px dashed var(--ios-muted);
    animation: iosPop 0.28s var(--ios-ease) both;
}}

/* iOS Inputs & Uploader (14px radius) */
.stTextArea textarea, .stTextInput input {{
    border-radius: 14px !important;
    border: 1px solid var(--ios-border) !important;
    background-color: var(--ios-surface-solid) !important;
    color: var(--ios-ink) !important;
    font-size: 13.5px !important;
    padding: 12px 14px !important;
    box-shadow: var(--ios-shadow) !important;
    transition: all 0.2s var(--ios-ease) !important;
}}

.stTextArea textarea:focus, .stTextInput input:focus {{
    border-color: var(--ios-accent) !important;
    box-shadow: 0 0 0 3px var(--ios-accent-soft) !important;
}}

[data-testid="stFileUploader"] {{
    background: var(--ios-surface) !important;
    backdrop-filter: blur(20px) saturate(180%);
    -webkit-backdrop-filter: blur(20px) saturate(180%);
    border: 1.5px dashed var(--ios-border) !important;
    border-radius: 14px !important;
    padding: 14px 16px;
    transition: all 0.22s var(--ios-ease);
}}

[data-testid="stFileUploader"]:hover {{
    border-color: var(--ios-accent) !important;
}}

[data-testid="stFileUploader"] [data-testid="stFileUploaderDropzone"] {{
    border: none !important;
    background: transparent !important;
    padding: 4px 0 !important;
}}

[data-testid="stFileUploader"] button {{
    border-radius: 10px !important;
    border: 1px solid var(--ios-border) !important;
    background: var(--ios-muted-bg) !important;
    color: var(--ios-ink) !important;
    font-weight: 500 !important;
    display: inline-flex !important;
    align-items: center !important;
    gap: 6px !important;
    white-space: nowrap !important;
}}

[data-testid="stFileUploader"] section {{ padding: 0 !important; }}

/* iOS Grouped Checkbox Rows */
[data-testid="stCheckbox"] {{
    background: var(--ios-surface);
    border: 1px solid var(--ios-border);
    border-radius: 14px;
    padding: 9px 14px;
    margin-bottom: 6px;
    box-shadow: 0 1px 2px rgba(0, 0, 0, 0.03);
    transition: all 0.18s var(--ios-ease);
    animation: iosFadeUp 0.3s var(--ios-ease) both;
}}

[data-testid="stCheckbox"]:hover {{
    border-color: var(--ios-accent);
    transform: translateX(2px);
}}

/* iOS Buttons (14px radius, B&W) */
.stButton > button, .stDownloadButton > button {{
    border-radius: 14px !important;
    font-weight: 600 !important;
    font-size: 13.5px !important;
    padding: 9px 18px !important;
    border: 1px solid var(--ios-border) !important;
    background: var(--ios-surface-solid) !important;
    color: var(--ios-ink) !important;
    box-shadow: var(--ios-shadow) !important;
    transition: all 0.18s var(--ios-ease) !important;
}}

.stButton > button:hover, .stDownloadButton > button:hover {{
    border-color: var(--ios-accent) !important;
    transform: translateY(-1px);
}}

.stButton > button[kind="primary"] {{
    background: var(--ios-accent) !important;
    color: var(--ios-accent-fg) !important;
    border-color: var(--ios-accent) !important;
}}

.stButton > button[kind="primary"]:hover {{
    opacity: 0.88;
    transform: translateY(-1px);
}}

.stButton > button:active, .stDownloadButton > button:active {{
    transform: scale(0.97) !important;
}}

/* iOS Segmented Controls (st.tabs) */
[data-testid="stTabs"] [role="tablist"] {{
    background: var(--ios-muted-bg);
    padding: 4px;
    border-radius: 9999px;
    gap: 4px;
    border: none !important;
    display: inline-flex;
    width: 100%;
}}

[data-testid="stTabs"] [role="tab"] {{
    border-radius: 9999px !important;
    padding: 6px 14px !important;
    font-size: 12.5px !important;
    font-weight: 600 !important;
    color: var(--ios-secondary) !important;
    border: none !important;
    transition: all 0.22s var(--ios-ease) !important;
    flex: 1;
    justify-content: center;
}}

[data-testid="stTabs"] [role="tab"][aria-selected="true"] {{
    background: {tab_active_bg} !important;
    color: {tab_active_fg} !important;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.14) !important;
}}

[data-testid="stTabs"] [data-baseweb="tab-highlight"],
[data-testid="stTabs"] [data-baseweb="tab-border"] {{
    display: none !important;
}}

[data-testid="stTabPanel"] {{
    animation: iosFadeUp 0.28s var(--ios-ease) both;
}}

/* Expander */
[data-testid="stExpander"] {{
    border-radius: 16px !important;
    border: 1px solid var(--ios-border) !important;
    background: var(--ios-surface) !important;
}}
</style>
"""


def render_nav_html(
    has_v1: bool = False,
    has_v2: bool = False,
    has_jobs: bool = False,
) -> str:
    """Return the frosted iOS pill top navigation bar with live section links."""
    gap_cls = "ios-nav-pill active" if has_v1 else "ios-nav-pill"
    v_cls = "ios-nav-pill active" if has_v2 else "ios-nav-pill"
    jobs_cls = "ios-nav-pill active" if has_jobs else "ios-nav-pill"
    return f"""
<div class="ios-nav">
    <div class="ios-brand">
        <span class="ios-app-icon">AI</span>
        <span>AI Resume Intelligence</span>
    </div>
    <div class="ios-nav-pills">
        <a class="ios-nav-pill active" href="#analyzer">Analyzer</a>
        <a class="{gap_cls}" href="#gap-bridge">Gap Bridge</a>
        <a class="{v_cls}" href="#compare-versions">v1 / v2</a>
        <a class="{jobs_cls}" href="#live-jobs"><span class="ios-live-dot"></span>Live Jobs</a>
    </div>
</div>
"""


def render_gauge_card(label: str, value_pct: float, subtitle: str, dark_mode: bool = False) -> str:
    """Render an Apple Health–style animated SVG radial ring gauge."""
    clamped = max(0.0, min(100.0, float(value_pct)))
    radius = 52
    circumference = 2 * 3.14159265 * radius
    offset = circumference * (1.0 - clamped / 100.0)
    color = score_color(clamped, dark_mode=dark_mode)
    return f"""
    <div class="gauge-card">
        <div class="gauge-wrap">
            <svg class="gauge-svg" viewBox="0 0 120 120">
                <circle class="gauge-track" cx="60" cy="60" r="{radius}" />
                <circle
                    class="gauge-progress"
                    cx="60" cy="60" r="{radius}"
                    stroke="{color}"
                    stroke-dasharray="{circumference:.1f}"
                    stroke-dashoffset="{offset:.1f}"
                />
            </svg>
            <div class="gauge-center">
                <div class="gauge-value">{clamped:.0f}%</div>
                <div class="gauge-sub">{subtitle}</div>
            </div>
        </div>
        <div class="gauge-label">{label}</div>
    </div>
    """


def render_score_bar_graph(match_pct: float, readiness_pct: float, dark_mode: bool = False) -> str:
    """Render an iOS rounded horizontal comparison bar graph."""
    m_color = score_color(match_pct, dark_mode=dark_mode)
    r_color = score_color(readiness_pct, dark_mode=dark_mode)
    return f"""
    <div class="bar-graph-card">
        <div class="bar-row">
            <div class="bar-head"><span>Match Score</span><span class="bar-val">{match_pct:.1f}%</span></div>
            <div class="bar-track"><div class="bar-fill" style="width:{max(0.0, min(100.0, match_pct)):.1f}%; background:{m_color};"></div></div>
        </div>
        <div class="bar-row">
            <div class="bar-head"><span>Job Readiness</span><span class="bar-val">{readiness_pct:.0f}%</span></div>
            <div class="bar-track"><div class="bar-fill" style="width:{max(0.0, min(100.0, readiness_pct)):.1f}%; background:{r_color};"></div></div>
        </div>
    </div>
    """


_HARD_SKILL_TERMS = {
    "python", "java", "javascript", "typescript", "c++", "c#", "go", "rust",
    "ruby", "php", "scala", "r", "sql", "machine learning", "deep learning",
    "nlp", "computer vision", "llm", "generative ai", "statistics",
    "feature engineering", "model evaluation", "data science", "data analysis",
    "exploratory data analysis", "supervised learning", "regression", "classification",
}

_TOOLS_TECH_TERMS = {
    "react", "next.js", "angular", "vue", "node.js", "django", "flask", "fastapi",
    "spring boot", "graphql", "rest api", "microservices", "redis", "celery",
    "postgresql", "mysql", "mongodb", "sqlite", "snowflake", "bigquery", "kafka",
    "airflow", "spark", "pyspark", "etl", "pandas", "numpy", "matplotlib",
    "seaborn", "plotly", "scikit-learn", "tensorflow", "pytorch", "keras",
    "aws", "azure", "gcp", "docker", "kubernetes", "terraform", "ansible",
    "jenkins", "github actions", "ci/cd", "linux", "git", "github", "streamlit",
    "mlops", "jupyter", "tableau", "power bi", "excel",
}


def compute_category_scores(
    resume_text: str,
    jd_skills: list[str],
    matched_skills: list[str],
    learned_skills: list[str] | None = None,
) -> dict[str, float]:
    """Compute transparent, rule-based 0-100 category scores."""
    import re

    covered = {s.strip().lower() for s in matched_skills} | {
        s.strip().lower() for s in (learned_skills or [])
    }
    jd_set = {s.strip().lower() for s in jd_skills}

    # 1. Hard Skills
    jd_hard = jd_set & _HARD_SKILL_TERMS
    if jd_hard:
        hard_score = (len(jd_hard & covered) / len(jd_hard)) * 100.0
    elif jd_set:
        hard_score = (len(jd_set & covered) / len(jd_set)) * 100.0
    else:
        hard_score = 0.0

    # 2. Tools & Tech
    jd_tools = jd_set & _TOOLS_TECH_TERMS
    if jd_tools:
        tools_score = (len(jd_tools & covered) / len(jd_tools)) * 100.0
    elif jd_set:
        tools_score = (len(jd_set & covered) / len(jd_set)) * 100.0
    else:
        tools_score = 0.0

    # 3. Experience Alignment (action verbs + project/experience evidence + skill ratio)
    resume_lower = resume_text.lower()
    verbs = ["built", "developed", "implemented", "designed", "led", "deployed", "created", "optimized", "analyzed"]
    verb_hits = sum(1 for v in verbs if re.search(rf"\b{v}\b", resume_lower))
    verb_pct = min(100.0, (verb_hits / 3.0) * 100.0)
    skill_pct = (len(jd_set & covered) / len(jd_set) * 100.0) if jd_set else verb_pct
    exp_score = (0.65 * skill_pct) + (0.35 * verb_pct)

    # 4. ATS Readability (sections, clean length, email/contact, clear structure)
    ats_checks = [
        bool(re.search(r"(skills|technical skills|core skills)", resume_lower)),
        bool(re.search(r"(experience|projects)", resume_lower)),
        bool(re.search(r"(education|b\.sc|b\.tech|m\.sc|bachelor|master|university)", resume_lower)),
        len(resume_text.split()) >= 40,
        bool(re.search(r"[\w.+-]+@[\w-]+\.[\w.-]+", resume_text)),
    ]
    ats_score = (sum(1 for c in ats_checks if c) / len(ats_checks)) * 100.0

    return {
        "Hard Skills": round(min(100.0, max(0.0, hard_score)), 1),
        "Tools & Tech": round(min(100.0, max(0.0, tools_score)), 1),
        "Experience Alignment": round(min(100.0, max(0.0, exp_score)), 1),
        "ATS Readability": round(min(100.0, max(0.0, ats_score)), 1),
    }


def render_coverage_ring(
    coverage_pct: float,
    covered_count: int,
    total_count: int,
    delta_pct: float = 0.0,
    dark_mode: bool = False,
) -> str:
    """Hero Apple Health–style JD Skill Coverage Ring."""
    clamped = max(0.0, min(100.0, float(coverage_pct)))
    radius = 64
    circumference = 2 * 3.14159265 * radius
    offset = circumference * (1.0 - clamped / 100.0)
    color = score_color(clamped, dark_mode=dark_mode)
    delta_badge = ""
    if delta_pct > 0:
        badge_bg = "rgba(255,255,255,0.14)" if dark_mode else "rgba(0,0,0,0.08)"
        badge_fg = "#FFFFFF" if dark_mode else "#000000"
        delta_badge = (
            f'<div style="display:inline-block;margin-top:8px;padding:3px 10px;'
            f'border-radius:9999px;font-size:12px;font-weight:600;'
            f'background:{badge_bg};color:{badge_fg};'
            f'font-variant-numeric:tabular-nums;">+{delta_pct:.1f}% vs baseline</div>'
        )
    return f"""
    <div class="gauge-card" style="padding:24px 20px;">
        <div class="gauge-wrap" style="width:168px;height:168px;">
            <svg class="gauge-svg" viewBox="0 0 150 150" style="width:168px;height:168px;">
                <circle class="gauge-track" cx="75" cy="75" r="{radius}" style="stroke-width:14;" />
                <circle
                    class="gauge-progress"
                    cx="75" cy="75" r="{radius}"
                    stroke="{color}"
                    style="stroke-width:14;"
                    stroke-dasharray="{circumference:.1f}"
                    stroke-dashoffset="{offset:.1f}"
                />
            </svg>
            <div class="gauge-center">
                <div class="gauge-value" style="font-size:34px;">{clamped:.0f}%</div>
                <div class="gauge-sub tabular-nums">{covered_count}/{total_count} skills</div>
            </div>
        </div>
        <div class="gauge-label" style="font-size:14px;">JD Skill Coverage (%)</div>
        {delta_badge}
    </div>
    """


def render_skill_distribution_bar(
    matched_count: int,
    learned_count: int,
    gap_count: int,
    dark_mode: bool = False,
) -> str:
    """Single sleek horizontal stacked pill bar: Matched | Learned | Gaps."""
    total = max(1, matched_count + learned_count + gap_count)
    m_pct = (matched_count / total) * 100.0
    l_pct = (learned_count / total) * 100.0
    g_pct = (gap_count / total) * 100.0
    green = "#FFFFFF" if dark_mode else "#000000"
    indigo = "#8E8E93" if dark_mode else "#525252"
    red = "#3A3A3C" if dark_mode else "#D4D4D8"
    muted = "#AEAEB2" if dark_mode else "#525252"
    return f"""
    <div class="bar-graph-card">
        <div class="bar-head" style="margin-bottom:10px;">
            <span style="font-weight:600;color:var(--ios-ink);">Skill Distribution</span>
            <span class="bar-val">{matched_count + learned_count + gap_count} tracked</span>
        </div>
        <div style="display:flex;height:14px;width:100%;border-radius:9999px;overflow:hidden;background:var(--ios-muted-bg);gap:2px;">
            <div style="width:{m_pct:.1f}%;background:{green};transition:width 0.55s var(--ios-ease);"></div>
            <div style="width:{l_pct:.1f}%;background:{indigo};transition:width 0.55s var(--ios-ease);"></div>
            <div style="width:{g_pct:.1f}%;background:{red};transition:width 0.55s var(--ios-ease);"></div>
        </div>
        <div style="display:flex;gap:14px;flex-wrap:wrap;margin-top:10px;font-size:12px;color:{muted};font-variant-numeric:tabular-nums;">
            <span><span style="display:inline-block;width:8px;height:8px;border-radius:9999px;background:{green};margin-right:5px;"></span>Matched: <strong>{matched_count}</strong></span>
            <span><span style="display:inline-block;width:8px;height:8px;border-radius:9999px;background:{indigo};margin-right:5px;"></span>Learned: <strong>{learned_count}</strong></span>
            <span><span style="display:inline-block;width:8px;height:8px;border-radius:9999px;background:{red};margin-right:5px;"></span>Gaps: <strong>{gap_count}</strong></span>
        </div>
    </div>
    """


def render_category_bar_chart(
    category_scores: dict[str, float],
    dark_mode: bool = False,
) -> str:
    """Rounded pill horizontal bar chart for key match categories."""
    rows = []
    for name, pct in category_scores.items():
        color = score_color(pct, dark_mode=dark_mode)
        rows.append(
            f'<div class="bar-row">'
            f'  <div class="bar-head"><span>{name}</span><span class="bar-val">{pct:.0f}%</span></div>'
            f'  <div class="bar-track" style="height:11px;">'
            f'    <div class="bar-fill" style="width:{max(0.0, min(100.0, pct)):.1f}%;background:{color};"></div>'
            f'  </div>'
            f'</div>'
        )
    return (
        '<div class="bar-graph-card">'
        '<div class="bar-head" style="margin-bottom:12px;">'
        '<span style="font-weight:600;color:var(--ios-ink);">Category Match Breakdown</span>'
        '<span class="bar-val">0–100%</span>'
        '</div>'
        + "".join(rows)
        + '</div>'
    )


def render_before_after_chart(
    v1_scores: dict[str, float],
    v2_scores: dict[str, float],
    dark_mode: bool = False,
) -> str:
    """Grouped rounded bar chart comparing Resume v1 (Current) vs Resume v2 (Post-Upskill)."""
    v1_color = "#636366" if dark_mode else "#A3A3A3"
    v2_color = "#FFFFFF" if dark_mode else "#000000"
    green = "#FFFFFF" if dark_mode else "#000000"
    muted = "#AEAEB2" if dark_mode else "#525252"

    groups = []
    for label in v1_scores:
        s1 = max(0.0, min(100.0, float(v1_scores.get(label, 0.0))))
        s2 = max(0.0, min(100.0, float(v2_scores.get(label, 0.0))))
        delta = round(s2 - s1, 1)
        bar2_color = green if s2 >= 80 else v2_color
        delta_html = (
            f'<span style="color:{green};font-weight:600;margin-left:6px;">+{delta:.0f}%</span>'
            if delta > 0
            else ""
        )
        groups.append(
            f'<div style="margin-bottom:14px;">'
            f'  <div class="bar-head" style="margin-bottom:5px;">'
            f'    <span style="font-weight:600;color:var(--ios-ink);">{label}</span>'
            f'    <span class="bar-val">{s1:.0f}% → {s2:.0f}%{delta_html}</span>'
            f'  </div>'
            f'  <div class="bar-track" style="height:8px;margin-bottom:4px;">'
            f'    <div class="bar-fill" style="width:{s1:.1f}%;background:{v1_color};"></div>'
            f'  </div>'
            f'  <div class="bar-track" style="height:10px;">'
            f'    <div class="bar-fill" style="width:{s2:.1f}%;background:{bar2_color};"></div>'
            f'  </div>'
            f'</div>'
        )

    return f"""
    <div class="bar-graph-card">
        <div class="bar-head" style="margin-bottom:14px;">
            <span style="font-weight:600;font-size:14px;color:var(--ios-ink);">Before vs. After Growth — Resume v1 vs. Resume v2</span>
            <span style="font-size:12px;color:{muted};">
                <span style="display:inline-block;width:8px;height:8px;border-radius:9999px;background:{v1_color};margin-right:4px;"></span>v1 Current
                &nbsp;&nbsp;
                <span style="display:inline-block;width:8px;height:8px;border-radius:9999px;background:{v2_color};margin-right:4px;"></span>v2 Post-Upskill
            </span>
        </div>
        {"".join(groups)}
    </div>
    """
