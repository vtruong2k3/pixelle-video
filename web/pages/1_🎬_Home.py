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
Home Page - Main video generation interface
"""

import sys
from pathlib import Path

# Add project root to sys.path
_script_dir = Path(__file__).resolve().parent
_project_root = _script_dir.parent.parent
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

import streamlit as st  # type: ignore

from web.state.session import init_session_state, init_i18n, get_pixelle_video  # type: ignore
from web.components.dark_theme import inject_dark_theme  # type: ignore
from web.components.sidebar import render_sidebar  # type: ignore
from web.i18n import tr  # type: ignore

# Page config
st.set_page_config(
    page_title="Home - Pixelle-Video",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_dark_theme()


def main():
    """Main UI entry point"""
    init_session_state()
    init_i18n()

    # Render sidebar navigation
    render_sidebar(current_page="home")

    # Initialize Pixelle-Video core
    pixelle_video = get_pixelle_video()

    # ── Page header ──────────────────────────────────────────────────────
    st.markdown(
        '<div class="page-title">🎬 Create Video</div>'
        '<div class="page-subtitle">Generate AI-powered short videos automatically</div>',
        unsafe_allow_html=True,
    )

    # ── Pipeline Selection via session state (sidebar drives this) ───────
    from web.pipelines import get_all_pipeline_uis  # type: ignore

    pipelines = get_all_pipeline_uis()

    # Get selected pipeline index from sidebar state (default 0)
    selected_idx = st.session_state.get("sidebar_pipeline", 0)
    selected_idx = min(selected_idx, len(pipelines) - 1)

    # Show pipeline description if available
    pipeline = pipelines[selected_idx]
    if pipeline.description:
        st.caption(pipeline.description)

    # Render the selected pipeline
    pipeline.render(pixelle_video)


if __name__ == "__main__":
    main()
else:
    main()
