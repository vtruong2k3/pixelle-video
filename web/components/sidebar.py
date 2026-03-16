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
Sidebar navigation component for Pixelle-Video Web UI.

Renders:
  - Branding / logo  (gradient icon + name)
  - Config status badge
  - Pipeline navigation (HTML items with real active state)
  - Navigation links  (History, Settings)
  - Language selector (with flag icons)
  - Version / GitHub footer
"""

import streamlit as st  # type: ignore

from web.i18n import tr, get_available_languages, set_language  # type: ignore
from web.utils.async_helpers import get_project_version  # type: ignore
from web.utils.streamlit_helpers import safe_rerun  # type: ignore
from pixelle_video.config import config_manager  # type: ignore


def _html(content: str):
    """Shorthand for rendering raw HTML."""
    st.markdown(content, unsafe_allow_html=True)


def render_sidebar(current_page: str = "home"):
    """
    Render the full sidebar navigation.

    Args:
        current_page: 'home', 'history', or 'settings'
    """
    with st.sidebar:

        # ── Branding ──────────────────────────────────────────────────────────
        _html("""
        <div class="sidebar-brand">
            <div class="sidebar-brand-logo">
                <span class="sidebar-brand-icon-inner">🎬</span>
            </div>
            <div class="sidebar-brand-info">
                <div class="sidebar-brand-text">Pixelle</div>
                <div class="sidebar-brand-sub">AI VIDEO ENGINE</div>
            </div>
        </div>
        """)

        # ── Config status badge ───────────────────────────────────────────────
        is_configured = config_manager.validate()
        if is_configured:
            _html("""
            <div class="config-status ok">
                <span class="dot"></span>
                <span>API Connected</span>
            </div>
            """)
        else:
            _html("""
            <div class="config-status warn">
                <span class="dot"></span>
                <span>API Not Configured</span>
            </div>
            """)

        # ── CREATE section ────────────────────────────────────────────────────
        _html('<div class="sidebar-section-label">✦ CREATE</div>')

        if "sidebar_pipeline" not in st.session_state:
            st.session_state.sidebar_pipeline = 0

        _pipeline_configs = [
            ("pipeline.quick_create.name",    "Quick Create",    "⚡"),
            ("pipeline.asset_based.name",     "Asset Based",     "📦"),
            ("pipeline.digital_human.name",   "Digital Human",   "👤"),
            ("pipeline.i2v.name",             "Image to Video",  "🖼️"),
            ("pipeline.action_transfer.name", "Action Transfer",  "💃"),
        ]

        for idx, (label_key, fallback, icon) in enumerate(_pipeline_configs):
            label = tr(label_key) or fallback
            is_active = (current_page == "home"
                         and st.session_state.get("sidebar_pipeline", 0) == idx)
            active_cls = "active" if is_active else ""
            active_dot = "<span class='nav-active-dot'></span>" if is_active else ""

            # Visual HTML item (appearance only)
            _html(f"""
            <div class="sidebar-nav-item {active_cls}">
                <span class="nav-icon">{icon}</span>
                <span class="nav-label">{label}</span>
                {active_dot}
            </div>
            """)

            # Hidden Streamlit button handles the actual click
            clicked = st.button(label, key=f"nav_pipeline_{idx}", use_container_width=True)
            if clicked:
                st.session_state.sidebar_pipeline = idx
                if current_page != "home":
                    st.switch_page("pages/1_🎬_Home.py")
                else:
                    safe_rerun()

        # ── NAVIGATE section ──────────────────────────────────────────────────
        _html('<hr class="sidebar-divider"><div class="sidebar-section-label">✦ NAVIGATE</div>')

        # History
        hist_label = tr("History") or "nav.history"
        hist_active_cls = "active" if current_page == "history" else ""
        hist_dot = "<span class='nav-active-dot'></span>" if current_page == "history" else ""
        _html(f"""
        <div class="sidebar-nav-item {hist_active_cls}">
            <span class="nav-icon">📚</span>
            <span class="nav-label">{hist_label}</span>
            {hist_dot}
        </div>
        """)
        if st.button(hist_label, key="nav_history", use_container_width=True):
            st.switch_page("pages/2_📚_History.py")

        # Settings
        set_label = tr("Settings") or "nav.settings"
        set_active_cls = "active" if current_page == "settings" else ""
        set_dot = "<span class='nav-active-dot'></span>" if current_page == "settings" else ""
        _html(f"""
        <div class="sidebar-nav-item {set_active_cls}">
            <span class="nav-icon">⚙️</span>
            <span class="nav-label">{set_label}</span>
            {set_dot}
        </div>
        """)
        if st.button(set_label, key="nav_settings", use_container_width=True):
            st.switch_page("pages/3_⚙️_Settings.py")

        # ── Language selector ─────────────────────────────────────────────────
        _html('<hr class="sidebar-divider">')

        languages = get_available_languages()
        lang_icons = {"zh_CN": "🇨🇳", "en": "🇺🇸", "vi": "🇻🇳", "ja": "🇯🇵", "ko": "🇰🇷"}
        lang_code_list = list(languages.keys())
        lang_options = [f"{lang_icons.get(code, '🌐')} {name}" for code, name in languages.items()]

        current_lang = st.session_state.get("language", "zh_CN")
        current_index = lang_code_list.index(current_lang) if current_lang in lang_code_list else 0

        _html('<div class="sidebar-lang-label">🌐 Language</div>')
        selected = st.selectbox(
            "Language",
            options=lang_options,
            index=current_index,
            key="sidebar_lang_select",
            label_visibility="collapsed",
        )
        selected_code = lang_code_list[lang_options.index(selected)]
        if selected_code != current_lang:
            st.session_state.language = selected_code
            set_language(selected_code)
            safe_rerun()

        # ── Footer ────────────────────────────────────────────────────────────
        version = get_project_version()
        github_url = "https://github.com/AIDC-AI/Pixelle-Video"
        _html(f"""
        <div class="sidebar-footer">
            <span class="sidebar-version">v{version}</span>
            <a href="{github_url}" target="_blank" class="sidebar-github-link">★ GitHub</a>
        </div>
        """)
