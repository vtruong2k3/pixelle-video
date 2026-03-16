# Copyright (C) 2025 AIDC-AI
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#     http://www.apache.org/licenses/LICENSE-2.0
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""
Dark Theme CSS injection for Pixelle-Video Web UI
"""

import streamlit as st  # type: ignore


DARK_THEME_CSS = """
<style>
/* ======================================================
   PIXELLE-VIDEO PREMIUM DARK THEME
   ====================================================== */

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

:root {
    --bg-primary:    #0c0c14;
    --bg-secondary:  #13131f;
    --bg-card:       #1a1a2e;
    --bg-hover:      #1f1f35;
    --accent:        #a78bfa;
    --accent-dark:   #7c3aed;
    --accent-glow:   rgba(167, 139, 250, 0.2);
    --accent-soft:   rgba(167, 139, 250, 0.08);
    --text-primary:  #e2e8f0;
    --text-muted:    #7c8ca0;
    --text-dim:      #4a5568;
    --border:        rgba(255,255,255,0.07);
    --border-accent: rgba(167, 139, 250, 0.3);
    --success:       #34d399;
    --warning:       #fbbf24;
    --error:         #f87171;
    --info:          #38bdf8;
    --radius-sm:     6px;
    --radius-md:     10px;
    --radius-lg:     14px;
    --radius-xl:     20px;
    --shadow:        0 4px 24px rgba(0,0,0,0.4);
    --shadow-glow:   0 0 32px rgba(167,139,250,0.12);
    --transition:    0.18s ease;
}

/* ======================================================   GLOBAL   ====================================================== */
html, body, [data-testid="stAppViewContainer"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
    background-color: var(--bg-primary) !important;
    color: var(--text-primary) !important;
}
[data-testid="stMain"] { background-color: var(--bg-primary) !important; }

/* Atmospheric gradient — z-index must be -1 so it never blocks sidebar toggle clicks */
[data-testid="stAppViewContainer"]::before {
    content: '';
    position: fixed;
    inset: 0;
    background:
        radial-gradient(ellipse at 15% 10%, rgba(124,58,237,0.06) 0%, transparent 55%),
        radial-gradient(ellipse at 85% 90%, rgba(56,189,248,0.04) 0%, transparent 55%);
    pointer-events: none;
    z-index: -1;
}

/* ======================================================   SIDEBAR   ====================================================== */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0f0f1e 0%, #0b0b18 100%) !important;
    border-right: 1px solid var(--border) !important;
}

/* Removed hidden collapse control to allow expanding when sidebar is closed */

[data-testid="stSidebarContent"] { padding: 0 !important; }

[data-testid="stSidebar"] ::-webkit-scrollbar { width: 3px; }
[data-testid="stSidebar"] ::-webkit-scrollbar-thumb {
    background: rgba(167,139,250,0.15); border-radius: 2px;
}

/* ── Branding ── */
.sidebar-brand {
    display: flex; align-items: center; gap: 12px;
    padding: 22px 18px 18px;
    border-bottom: 1px solid var(--border);
    margin-bottom: 6px;
}
.sidebar-brand-logo {
    width: 40px; height: 40px; border-radius: 12px; flex-shrink: 0;
    background: linear-gradient(135deg, #7c3aed 0%, #a78bfa 60%, #38bdf8 100%);
    display: flex; align-items: center; justify-content: center;
    box-shadow: 0 4px 16px rgba(124,58,237,0.45);
}
.sidebar-brand-icon-inner { font-size: 20px; line-height: 1; }
.sidebar-brand-info { display: flex; flex-direction: column; gap: 1px; }
.sidebar-brand-text {
    font-size: 16px; font-weight: 800; letter-spacing: -0.02em;
    background: linear-gradient(135deg, #a78bfa 0%, #818cf8 50%, #38bdf8 100%);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text;
}
.sidebar-brand-sub {
    font-size: 9px; color: var(--text-dim); font-weight: 600;
    letter-spacing: 0.12em; text-transform: uppercase;
}

/* ── Config status badge ── */
.config-status {
    display: flex; align-items: center; gap: 8px;
    padding: 7px 12px; margin: 8px 10px;
    border-radius: var(--radius-md); font-size: 11.5px; font-weight: 500;
}
.config-status.ok {
    background: rgba(52,211,153,0.07); border: 1px solid rgba(52,211,153,0.2); color: #6ee7b7;
}
.config-status.warn {
    background: rgba(251,191,36,0.07); border: 1px solid rgba(251,191,36,0.2); color: #fde68a;
}
.config-status .dot {
    width: 7px; height: 7px; border-radius: 50%; flex-shrink: 0;
    animation: pulse-dot 2.5s ease-in-out infinite;
}
.config-status.ok  .dot { background: var(--success); box-shadow: 0 0 6px var(--success); }
.config-status.warn .dot { background: var(--warning); box-shadow: 0 0 6px var(--warning); }
@keyframes pulse-dot {
    0%, 100% { opacity: 1; }  50% { opacity: 0.45; }
}

/* ── Section label ── */
.sidebar-section-label {
    font-size: 9.5px; font-weight: 700; letter-spacing: 0.1em; text-transform: uppercase;
    color: var(--text-dim); padding: 14px 18px 5px; user-select: none;
}

/* ── Nav items (HTML visual layer) ── */
.sidebar-nav-item {
    display: flex; align-items: center; gap: 10px;
    padding: 9px 14px 9px 16px; margin: 1px 8px;
    border-radius: var(--radius-md); cursor: pointer;
    transition: background var(--transition), border-color var(--transition), color var(--transition);
    font-size: 13px; font-weight: 500; color: var(--text-muted);
    border: 1px solid transparent; position: relative;
    pointer-events: none; /* clicks handled by hidden buttons below */
}
.sidebar-nav-item .nav-icon { font-size: 14px; width: 20px; text-align: center; flex-shrink: 0; }
.sidebar-nav-item .nav-label { flex: 1; }
.sidebar-nav-item.active {
    background: linear-gradient(90deg, rgba(124,58,237,0.18) 0%, rgba(167,139,250,0.08) 100%);
    color: var(--accent); border-color: rgba(167,139,250,0.25);
}
/* Glowing left bar for active item */
.sidebar-nav-item.active::before {
    content: ''; position: absolute; left: -8px; top: 20%; bottom: 20%;
    width: 3px; border-radius: 2px;
    background: linear-gradient(180deg, var(--accent-dark), var(--accent));
    box-shadow: 0 0 8px rgba(167,139,250,0.7);
}
.nav-active-dot {
    width: 6px; height: 6px; border-radius: 50%; flex-shrink: 0;
    background: var(--accent); box-shadow: 0 0 8px rgba(167,139,250,0.8);
    margin-left: auto;
    animation: pulse-dot 2s ease-in-out infinite;
}

/* ── Hidden Streamlit buttons (click handlers) ── */
[data-testid="stSidebar"] .stButton > button {
    position: absolute !important;
    width: calc(100% - 16px) !important;
    height: 38px !important;
    opacity: 0 !important;
    margin-top: -40px !important;
    z-index: 10 !important;
    cursor: pointer !important;
    pointer-events: all !important;
    border-radius: var(--radius-md) !important;
    padding: 0 !important;
    border: none !important;
    background: transparent !important;
}

/* ── Sidebar divider ── */
.sidebar-divider { border: none; border-top: 1px solid rgba(255,255,255,0.05); margin: 6px 14px; }

/* ── Language selector ── */
.sidebar-lang-label {
    font-size: 10px; font-weight: 600; letter-spacing: 0.06em;
    color: var(--text-dim); padding: 6px 18px 4px;
    text-transform: uppercase;
}
[data-testid="stSidebar"] .stSelectbox > div > div {
    background: rgba(20,20,35,0.6) !important; border: 1px solid var(--border) !important;
    font-size: 12.5px !important; border-radius: var(--radius-md) !important;
    color: var(--text-muted) !important;
    padding: 0 8px !important;
}
[data-testid="stSidebar"] .stSelectbox > div > div:hover {
    border-color: var(--border-accent) !important;
    background: rgba(30,30,50,0.7) !important;
}

/* ── Footer ── */
.sidebar-footer {
    padding: 12px 18px 18px; margin-top: auto;
    font-size: 11px; color: var(--text-dim);
    display: flex; align-items: center; justify-content: space-between;
    border-top: 1px solid rgba(255,255,255,0.04);
}
.sidebar-version {
    background: rgba(167,139,250,0.1); color: rgba(167,139,250,0.7);
    border: 1px solid rgba(167,139,250,0.15);
    padding: 2px 8px; border-radius: 20px; font-size: 10px; font-weight: 600;
}
.sidebar-github-link {
    color: var(--text-dim) !important; text-decoration: none !important;
    font-size: 11px; font-weight: 500;
    transition: color var(--transition) !important;
}
.sidebar-github-link:hover { color: var(--accent) !important; }

/* ====================================================== SAC COMPONENTS ====================================================== */

/* ── sac.tabs ── */
.ant-tabs-nav {
    background: transparent !important;
    border-bottom: 1px solid var(--border) !important;
    margin-bottom: 16px !important;
}
.ant-tabs-tab {
    color: var(--text-dim) !important;
    font-size: 13px !important; font-weight: 500 !important;
    padding: 8px 14px !important;
    transition: all var(--transition) !important;
}
.ant-tabs-tab:hover { color: var(--text-primary) !important; background: rgba(167,139,250,0.06) !important; }
.ant-tabs-tab.ant-tabs-tab-active .ant-tabs-tab-btn { color: var(--accent) !important; font-weight: 700 !important; }
.ant-tabs-ink-bar {
    background: linear-gradient(90deg, var(--accent-dark), var(--accent)) !important;
    height: 2px !important; border-radius: 2px !important;
}

/* ── sac.steps ── */
.ant-steps { padding: 10px 0 6px !important; }
.ant-steps-item-title { font-size: 11px !important; font-weight: 600 !important; color: var(--text-muted) !important; }
.ant-steps-item-process .ant-steps-item-title { color: var(--accent) !important; }
.ant-steps-item-finish .ant-steps-item-title  { color: var(--text-dim) !important; }
.ant-steps-item-icon {
    background: var(--bg-card) !important; border-color: var(--border) !important;
    width: 26px !important; height: 26px !important; line-height: 24px !important; font-size: 12px !important;
}
.ant-steps-item-process .ant-steps-item-icon {
    background: var(--accent) !important; border-color: var(--accent) !important;
    box-shadow: 0 0 10px rgba(167,139,250,0.5) !important;
}
.ant-steps-item-finish .ant-steps-item-icon {
    background: rgba(52,211,153,0.12) !important; border-color: var(--success) !important;
}
.ant-steps-item-finish .ant-steps-item-icon .anticon { color: var(--success) !important; }
.ant-steps-item-tail::after { background: var(--border) !important; }
.ant-steps-item-finish .ant-steps-item-tail::after { background: var(--success) !important; }

/* ======================================================   PAGE HEADER   ====================================================== */
.page-title {
    font-size: 22px; font-weight: 700; margin-bottom: 4px; line-height: 1.2;
    background: linear-gradient(135deg, #a78bfa 0%, #818cf8 50%, #38bdf8 100%);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text;
}
.page-subtitle { font-size: 13px; color: var(--text-muted); margin-bottom: 20px; }

/* Settings page */
.settings-section-title {
    font-size: 13px; font-weight: 600; color: var(--accent);
    letter-spacing: 0.03em; text-transform: uppercase;
    padding-bottom: 6px; border-bottom: 1px solid var(--border-accent); margin-bottom: 12px;
}
.settings-card {
    background: var(--bg-card); border: 1px solid var(--border);
    border-radius: var(--radius-lg); padding: 20px; margin-bottom: 16px;
    transition: border-color var(--transition), box-shadow var(--transition);
}
.settings-card:hover { border-color: var(--border-accent); box-shadow: 0 0 24px var(--accent-glow); }

/* ======================================================   TABS   ====================================================== */
[data-testid="stTabs"] [data-baseweb="tab-list"] {
    background: var(--bg-card) !important;
    border-radius: var(--radius-xl) !important;
    padding: 4px !important;
    border: 1px solid var(--border) !important;
    gap: 4px !important;
}
[data-testid="stTabs"] [data-baseweb="tab"] {
    border-radius: var(--radius-lg) !important; color: var(--text-muted) !important;
    font-weight: 500 !important; font-size: 13px !important;
    padding: 8px 18px !important; transition: all var(--transition) !important;
    border: 1px solid transparent !important; background: transparent !important;
}
[data-testid="stTabs"] [aria-selected="true"] {
    background: linear-gradient(135deg, var(--accent-dark) 0%, var(--accent) 100%) !important;
    color: white !important; box-shadow: 0 2px 14px var(--accent-glow) !important;
}
[data-testid="stTabs"] [data-baseweb="tab-highlight"] { display: none !important; }

/* ======================================================   BUTTONS   ====================================================== */
.stButton > button {
    background: var(--bg-card) !important; color: var(--text-primary) !important;
    border: 1px solid var(--border) !important; border-radius: var(--radius-md) !important;
    font-weight: 500 !important; font-size: 13px !important;
    padding: 9px 16px !important; transition: all var(--transition) !important;
}
.stButton > button:hover {
    border-color: var(--border-accent) !important; background: var(--accent-soft) !important;
    color: var(--accent) !important; transform: translateY(-1px) !important;
    box-shadow: 0 4px 16px var(--accent-glow) !important;
}
.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, var(--accent-dark) 0%, #9b59f5 50%, var(--accent) 100%) !important;
    color: white !important; border: none !important;
    box-shadow: 0 4px 20px var(--accent-glow) !important;
    font-size: 14px !important; padding: 11px 20px !important;
}
.stButton > button[kind="primary"]:hover {
    box-shadow: 0 6px 28px rgba(167,139,250,0.45) !important;
    transform: translateY(-2px) !important; color: white !important;
}

/* ======================================================   INPUTS & TEXTAREAS   ====================================================== */
/* Base input styling */
.stTextInput > div > div > input,
.stTextArea > div > div > textarea,
.stNumberInput > div > div > input {
    background: rgba(30, 30, 50, 0.6) !important;
    border: 1px solid rgba(255,255,255,0.08) !important;
    border-radius: var(--radius-md) !important;
    color: var(--text-primary) !important;
    font-size: 14px !important;
    padding: 12px 14px !important;
    transition: all 0.3s cubic-bezier(0.25, 0.8, 0.25, 1) !important;
    box-shadow: inset 0 2px 6px rgba(0,0,0,0.2) !important;
}

/* Hover effect */
.stTextInput > div > div > input:hover,
.stTextArea > div > div > textarea:hover,
.stNumberInput > div > div > input:hover {
    background: rgba(40, 40, 65, 0.7) !important;
    border-color: rgba(167, 139, 250, 0.4) !important;
}

/* Focus effect */
.stTextInput > div > div > input:focus,
.stTextArea > div > div > textarea:focus,
.stNumberInput > div > div > input:focus {
    background: rgba(20, 20, 35, 0.9) !important;
    border-color: var(--accent) !important;
    box-shadow: inset 0 2px 6px rgba(0,0,0,0.2), 0 0 0 3px rgba(167, 139, 250, 0.25) !important;
    outline: none !important;
}

/* Input labels */
.stTextInput label, .stTextArea label, .stNumberInput label {
    font-size: 12px !important;
    font-weight: 600 !important;
    color: var(--text-muted) !important;
    margin-bottom: 6px !important;
    letter-spacing: 0.05em !important;
}

/* ======================================================   CHECKBOXES & RADIOS   ====================================================== */
/* Custom Checkboxes */
[data-testid="stCheckbox"] label {
    display: flex !important;
    align-items: center !important;
    gap: 8px !important;
}
[data-testid="stCheckbox"] div[role="checkbox"] {
    background: rgba(30, 30, 50, 0.8) !important;
    border: 1px solid rgba(255,255,255,0.15) !important;
    border-radius: 4px !important;
    width: 20px !important;
    height: 20px !important;
    transition: all 0.2s ease !important;
}
[data-testid="stCheckbox"] div[role="checkbox"]:hover {
    border-color: var(--accent) !important;
    background: rgba(167, 139, 250, 0.1) !important;
}
[data-testid="stCheckbox"] div[aria-checked="true"] {
    background: linear-gradient(135deg, var(--accent-dark), var(--accent)) !important;
    border-color: transparent !important;
    box-shadow: 0 0 10px var(--accent-glow) !important;
}

/* Selectbox */
[data-testid="stSelectbox"] > div > div {
    background: rgba(30, 30, 50, 0.6) !important;
    border: 1px solid rgba(255,255,255,0.08) !important;
    border-radius: var(--radius-md) !important;
    color: var(--text-primary) !important;
    font-size: 14px !important;
    transition: all 0.3s ease !important;
}
[data-testid="stSelectbox"] > div > div:hover {
    border-color: rgba(167, 139, 250, 0.4) !important;
    background: rgba(40, 40, 65, 0.7) !important;
}
[data-testid="stSelectbox"] > div > div[aria-expanded="true"] {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 3px rgba(167, 139, 250, 0.25) !important;
}

[data-baseweb="menu"], [data-baseweb="popover"] {
    background: var(--bg-card) !important; border: 1px solid var(--border) !important;
    border-radius: var(--radius-md) !important; box-shadow: 0 8px 32px rgba(0,0,0,0.6) !important;
}
[data-baseweb="option"]:hover { background: var(--bg-hover) !important; }
[aria-selected="true"][data-baseweb="option"] { background: var(--accent-soft) !important; color: var(--accent) !important; }

/* ======================================================   RADIOS & SLIDERS   ====================================================== */
/* Radio Buttons */
[data-testid="stRadio"] label {
    font-size: 13.5px !important;
}
[data-testid="stRadio"] div[role="radiogroup"] > div {
    background: rgba(30,30,50,0.4) !important;
    border-radius: var(--radius-md) !important;
    padding: 6px 12px !important;
    border: 1px solid rgba(255,255,255,0.05) !important;
    margin-right: 8px !important;
    transition: all 0.2s ease !important;
}
[data-testid="stRadio"] div[role="radiogroup"] > div:hover {
    background: rgba(167, 139, 250, 0.08) !important;
    border-color: rgba(167, 139, 250, 0.3) !important;
}

/* Sliders */
[data-testid="stSlider"] > div > div > div {
    background: linear-gradient(90deg, var(--accent-dark), var(--accent)) !important;
}
[data-testid="stSlider"] div[role="slider"] {
    background: white !important;
    border: 2px solid var(--accent) !important;
    box-shadow: 0 0 10px rgba(167, 139, 250, 0.6) !important;
    width: 16px !important;
    height: 16px !important;
    transition: transform 0.1s !important;
}
[data-testid="stSlider"] div[role="slider"]:hover,
[data-testid="stSlider"] div[role="slider"]:active {
    transform: scale(1.2) !important;
}

/* ======================================================   EXPANDERS & CONTAINERS   ====================================================== */
[data-testid="stExpander"] {
    background: rgba(22, 22, 38, 0.6) !important;
    border: 1px solid rgba(255,255,255,0.06) !important;
    border-radius: var(--radius-lg) !important;
    overflow: hidden !important;
    transition: all 0.3s ease !important;
    box-shadow: 0 4px 20px rgba(0,0,0,0.15) !important;
}
[data-testid="stExpander"]:hover {
    border-color: rgba(167, 139, 250, 0.3) !important;
    box-shadow: 0 4px 24px rgba(167, 139, 250, 0.08) !important;
    transform: translateY(-1px) !important;
}
[data-testid="stExpander"] summary {
    background: transparent !important;
    padding: 14px 18px !important;
    font-size: 14px !important;
    font-weight: 600 !important;
    color: var(--text-primary) !important;
    letter-spacing: 0.02em !important;
}
[data-testid="stExpander"] summary:hover {
    color: var(--accent) !important;
    background: rgba(255,255,255,0.02) !important;
}

/* ======================================================   ALERTS   ====================================================== */
[data-testid="stAlert"] { border-radius: var(--radius-md) !important; border: none !important; }
.stInfo    { background: rgba(56,189,248,0.07) !important; border-left: 3px solid var(--info) !important; color: #7dd3fc !important; }
.stSuccess { background: rgba(52,211,153,0.07) !important; border-left: 3px solid var(--success) !important; color: #6ee7b7 !important; }
.stWarning { background: rgba(251,191,36,0.07) !important; border-left: 3px solid var(--warning) !important; color: #fde68a !important; }
.stError   { background: rgba(248,113,113,0.07) !important; border-left: 3px solid var(--error) !important; color: #fca5a5 !important; }

.stCaption, [data-testid="stCaptionContainer"] { color: var(--text-muted) !important; font-size: 11.5px !important; }

/* ======================================================   METRICS   ====================================================== */
[data-testid="stMetric"] {
    background: linear-gradient(135deg, rgba(30,30,50,0.8) 0%, rgba(20,20,35,0.8) 100%) !important;
    border: 1px solid rgba(255,255,255,0.08) !important;
    border-radius: var(--radius-xl) !important;
    padding: 18px 20px !important;
    box-shadow: 0 8px 32px rgba(0,0,0,0.2) !important;
    transition: all 0.3s ease !important;
}
[data-testid="stMetric"]:hover {
    transform: translateY(-3px) !important;
    border-color: rgba(167, 139, 250, 0.4) !important;
    box-shadow: 0 12px 36px rgba(167, 139, 250, 0.12) !important;
}
[data-testid="stMetric"] [data-testid="stMetricLabel"] {
    color: var(--accent) !important;
    font-size: 11px !important;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    font-weight: 600 !important;
}
[data-testid="stMetric"] [data-testid="stMetricValue"] {
    color: white !important;
    font-size: 32px !important;
    font-weight: 800 !important;
    letter-spacing: -0.02em;
    text-shadow: 0 2px 10px rgba(0,0,0,0.3) !important;
}

/* ======================================================   FILE UPLOADER   ====================================================== */
[data-testid="stFileUploaderDropzone"] {
    background: rgba(30, 30, 50, 0.4) !important;
    border: 2px dashed rgba(167, 139, 250, 0.4) !important;
    border-radius: var(--radius-xl) !important;
    transition: all var(--transition) !important;
    padding: 24px !important;
}
[data-testid="stFileUploaderDropzone"]:hover {
    border-color: var(--accent) !important;
    background: rgba(167, 139, 250, 0.08) !important;
    box-shadow: inset 0 0 0 2px rgba(167, 139, 250, 0.2) !important;
}

/* ======================================================   MISC   ====================================================== */
hr { border-color: rgba(255,255,255,0.06) !important; margin: 16px 0 !important; }
[data-testid="stMarkdownContainer"] strong { color: var(--accent) !important; }
[data-testid="stMarkdownContainer"] a {
    color: var(--accent) !important; text-decoration: none !important; transition: color var(--transition) !important;
}
[data-testid="stMarkdownContainer"] a:hover { color: #c4b5fd !important; text-decoration: underline !important; }

::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: var(--bg-secondary); }
::-webkit-scrollbar-thumb { background: rgba(167,139,250,0.25); border-radius: 4px; }
::-webkit-scrollbar-thumb:hover { background: var(--accent); }

footer { display: none !important; }

label[data-testid="stWidgetLabel"] {
    color: var(--text-muted) !important; font-size: 12px !important;
    font-weight: 600 !important; letter-spacing: 0.05em !important; text-transform: uppercase !important;
}

.stImage, .stVideo {
    border-radius: var(--radius-lg) !important;
    overflow: hidden !important;
    border: 1px solid var(--border) !important;
    box-shadow: 0 8px 32px rgba(0,0,0,0.3) !important;
}

/* ====================================================== BORDERED CONTAINERS → PREMIUM CARDS ====================================================== */
[data-testid="stVerticalBlockBorderWrapper"] {
    background: linear-gradient(160deg, rgba(26,26,48,0.98) 0%, rgba(18,18,34,0.98) 100%) !important;
    border: 1px solid var(--border) !important;
    border-radius: var(--radius-lg) !important;
    padding: 20px 22px !important;
    margin-bottom: 14px !important;
    box-shadow: 0 2px 16px rgba(0,0,0,0.3), inset 0 1px 0 rgba(255,255,255,0.04) !important;
    transition: border-color var(--transition), box-shadow var(--transition) !important;
}
[data-testid="stVerticalBlockBorderWrapper"]:hover {
    border-color: rgba(167,139,250,0.2) !important;
    box-shadow: 0 6px 28px rgba(0,0,0,0.36), 0 0 0 1px rgba(167,139,250,0.09) !important;
}

/* ── Nested bordered containers (inner sections) ── */
[data-testid="stVerticalBlockBorderWrapper"] [data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(255,255,255,0.022) !important;
    border: 1px solid rgba(255,255,255,0.055) !important;
    border-radius: var(--radius-md) !important;
    padding: 14px 16px !important;
    box-shadow: none !important;
    margin-bottom: 10px !important;
}
[data-testid="stVerticalBlockBorderWrapper"] [data-testid="stVerticalBlockBorderWrapper"]:hover {
    border-color: rgba(167,139,250,0.12) !important;
    box-shadow: none !important;
}

/* ── Section heading inside container ── */
[data-testid="stVerticalBlockBorderWrapper"] > div > div:first-child [data-testid="stMarkdownContainer"] p strong {
    font-size: 11px !important;
    font-weight: 700 !important;
    text-transform: uppercase !important;
    letter-spacing: 0.08em !important;
    color: var(--text-muted) !important;
}

/* ====================================================== GENERATE BUTTON (primary full-width) ====================================================== */
[data-testid="stVerticalBlockBorderWrapper"] .stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #5b21b6 0%, #7c3aed 45%, #a78bfa 100%) !important;
    font-size: 15px !important; font-weight: 700 !important;
    letter-spacing: 0.05em !important; text-transform: uppercase !important;
    padding: 14px 24px !important; border-radius: var(--radius-lg) !important;
    box-shadow:
        0 0 0 1px rgba(124,58,237,0.5),
        0 8px 32px rgba(91,33,182,0.5),
        inset 0 1px 0 rgba(255,255,255,0.15) !important;
    position: relative !important; overflow: hidden !important;
}
[data-testid="stVerticalBlockBorderWrapper"] .stButton > button[kind="primary"]::after {
    content: '';
    position: absolute; top: 0; left: -100%; width: 50%; bottom: 0;
    background: linear-gradient(90deg, transparent, rgba(255,255,255,0.12), transparent);
    animation: btn-sweep 3s ease-in-out infinite;
}
@keyframes btn-sweep {
    0%   { left: -100%; }
    40%, 100% { left: 200%; }
}
[data-testid="stVerticalBlockBorderWrapper"] .stButton > button[kind="primary"]:hover {
    box-shadow:
        0 0 0 1px rgba(167,139,250,0.6),
        0 12px 40px rgba(91,33,182,0.65),
        inset 0 1px 0 rgba(255,255,255,0.2) !important;
    transform: translateY(-2px) !important;
}

/* ====================================================== VIDEO OUTPUT PANEL ====================================================== */
[data-testid="stVideo"] {
    border-radius: var(--radius-xl) !important;
    border: 1px solid rgba(167,139,250,0.25) !important;
    box-shadow: 0 0 0 1px rgba(167,139,250,0.08), 0 16px 48px rgba(0,0,0,0.5), 0 0 60px rgba(109,40,217,0.12) !important;
}
[data-testid="stDownloadButton"] > button {
    background: linear-gradient(135deg, rgba(0,210,150,0.1) 0%, rgba(0,180,130,0.07) 100%) !important;
    border: 1px solid rgba(52,211,153,0.35) !important;
    color: var(--success) !important; font-weight: 600 !important;
    letter-spacing: 0.03em !important; border-radius: var(--radius-lg) !important;
}
[data-testid="stDownloadButton"] > button:hover {
    background: rgba(52,211,153,0.18) !important;
    border-color: var(--success) !important;
    box-shadow: 0 4px 20px rgba(52,211,153,0.28) !important;
    transform: translateY(-1px) !important;
    color: var(--success) !important;
}

/* ====================================================== ANIMATED PROGRESS BAR ====================================================== */
[data-testid="stProgress"] > div {
    background: rgba(255,255,255,0.05) !important;
    border-radius: 10px !important; height: 6px !important; overflow: hidden !important;
}
[data-testid="stProgress"] > div > div > div > div {
    background: linear-gradient(90deg, #6d28d9, #a78bfa 50%, #38bdf8) !important;
    background-size: 200% 100% !important;
    animation: progress-shimmer 2s linear infinite !important;
    border-radius: 10px !important;
}
@keyframes progress-shimmer {
    0%   { background-position: 200% center; }
    100% { background-position: -200% center; }
}

/* ====================================================== HISTORY CARDS ====================================================== */
.task-card {
    background: linear-gradient(135deg, rgba(26,26,46,0.92) 0%, rgba(18,18,34,0.92) 100%);
    border: 1px solid rgba(255,255,255,0.07);
    border-radius: var(--radius-lg); padding: 16px; cursor: pointer;
    transition: all 0.22s ease; position: relative; overflow: hidden;
}
.task-card::before {
    content: ''; position: absolute; top: 0; left: 0; right: 0; height: 1px;
    background: linear-gradient(90deg, transparent, rgba(167,139,250,0.35), transparent);
    opacity: 0; transition: opacity 0.22s ease;
}
.task-card:hover {
    border-color: rgba(167,139,250,0.3);
    box-shadow: 0 8px 28px rgba(0,0,0,0.35), 0 0 0 1px rgba(167,139,250,0.1);
    transform: translateY(-2px);
}
.task-card:hover::before { opacity: 1; }
.task-status-completed { color: var(--success); font-size: 11px; font-weight: 600; }
.task-status-failed    { color: var(--error);   font-size: 11px; font-weight: 600; }
.task-status-running   { color: var(--info);    font-size: 11px; font-weight: 600; }
.task-title {
    font-size: 13px; font-weight: 600; color: var(--text-primary); margin: 6px 0 4px; line-height: 1.4;
    overflow: hidden; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical;
}
.task-meta { font-size: 11px; color: var(--text-muted); display: flex; gap: 8px; flex-wrap: wrap; }

/* ====================================================== RADIO PILL TABS ====================================================== */
[data-testid="stVerticalBlockBorderWrapper"] [data-testid="stRadio"] > div {
    display: flex !important; gap: 6px !important;
    background: rgba(0,0,0,0.18) !important;
    padding: 4px !important; border-radius: 10px !important;
    border: 1px solid rgba(255,255,255,0.06) !important;
}
[data-testid="stVerticalBlockBorderWrapper"] [data-testid="stRadio"] > div > div {
    flex: 1 !important; text-align: center !important;
    border-radius: 8px !important; border: none !important;
    margin: 0 !important; padding: 5px 8px !important; background: transparent !important;
}

/* ====================================================== AUDIO PLAYER ====================================================== */
audio {
    width: 100% !important;
    border-radius: var(--radius-md) !important;
    height: 36px !important;
    accent-color: var(--accent) !important;
}
</style>
"""



def inject_dark_theme():
    """Inject premium dark theme CSS into the Streamlit app."""
    st.markdown(DARK_THEME_CSS, unsafe_allow_html=True)
