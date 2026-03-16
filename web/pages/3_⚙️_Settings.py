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
Settings Page — API Keys & System Configuration
"""

import sys
from pathlib import Path

# Add project root to sys.path
_script_dir = Path(__file__).resolve().parent
_project_root = _script_dir.parent.parent
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

import streamlit as st  # type: ignore
import streamlit_antd_components as sac  # type: ignore

from web.components.dark_theme import inject_dark_theme  # type: ignore
from web.components.sidebar import render_sidebar  # type: ignore
from web.i18n import tr, get_language  # type: ignore
from web.utils.streamlit_helpers import safe_rerun  # type: ignore
from web.state.session import init_session_state, init_i18n  # type: ignore
from pixelle_video.config import config_manager  # type: ignore

# Page config
st.set_page_config(
    page_title="Settings - Pixelle-Video",
    page_icon="⚙️",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_dark_theme()


def main():
    init_session_state()
    init_i18n()

    render_sidebar(current_page="settings")

    # ── Page header ─────────────────────────────────────────────────
    st.markdown(
        '<div class="page-title">⚙️ Settings</div>'
        '<div class="page-subtitle">Configure your AI models and cloud API keys</div>',
        unsafe_allow_html=True,
    )

    # ── Settings tabs ─────────────────────────────────────────────
    active_tab = sac.tabs(
        [
            sac.TabsItem(label="LLM",         icon="robot"),
            sac.TabsItem(label="ComfyUI",      icon="palette-fill"),
            sac.TabsItem(label="RunningHub",   icon="cloud-fill"),
            sac.TabsItem(label="Chainhub",     icon="lightning-charge-fill"),
        ],
        size="md",
        key="settings_tabs",
    )

    # ───────────────────────────────────────────────────────────────
    # TAB 1: LLM Configuration
    # ───────────────────────────────────────────────────────────────
    if active_tab == "LLM":
        st.markdown('<div class="settings-card">', unsafe_allow_html=True)
        st.markdown(
            '<div class="settings-section-title">🤖 LLM Configuration</div>',
            unsafe_allow_html=True,
        )

        from pixelle_video.llm_presets import get_preset_names, get_preset, find_preset_by_base_url_and_model  # type: ignore

        preset_names = get_preset_names() + ["Custom"]
        current_llm = config_manager.get_llm_config()

        current_preset = find_preset_by_base_url_and_model(
            current_llm["base_url"], current_llm["model"]
        )
        default_index = (
            preset_names.index(current_preset)
            if current_preset
            else len(preset_names) - 1
        )

        col_preset, col_link = st.columns([3, 1])
        with col_preset:
            selected_preset = st.selectbox(
                "Preset",
                options=preset_names,
                index=default_index,
                help=tr("settings.llm.quick_select_help"),
                key="settings_llm_preset",
            )

        if selected_preset != "Custom":
            preset_config = get_preset(selected_preset)
            if selected_preset == current_preset:
                default_api_key = current_llm["api_key"]
            else:
                default_api_key = preset_config.get("default_api_key", "")
            default_base_url = preset_config.get("base_url", "")
            default_model = preset_config.get("model", "")

            with col_link:
                if preset_config.get("api_key_url"):
                    st.markdown(
                        f"&nbsp;<br>🔑 [Get API Key]({preset_config['api_key_url']})",
                        unsafe_allow_html=True,
                    )
        else:
            default_api_key = current_llm["api_key"]
            default_base_url = current_llm["base_url"]
            default_model = current_llm["model"]

        llm_api_key = st.text_input(
            "API Key *",
            value=default_api_key,
            type="password",
            help=tr("settings.llm.api_key_help"),
            key=f"settings_llm_api_key_{selected_preset}",
        )
        llm_base_url = st.text_input(
            "Base URL *",
            value=default_base_url,
            help=tr("settings.llm.base_url_help"),
            key=f"settings_llm_base_url_{selected_preset}",
        )

        CUSTOM_OPT = f"✏️ {tr('settings.llm.custom_model')}"
        if "settings_llm_loaded_models" not in st.session_state:
            st.session_state.settings_llm_loaded_models = []

        model_options = [CUSTOM_OPT] + st.session_state.settings_llm_loaded_models
        default_model_index = (
            model_options.index(default_model)
            if default_model in st.session_state.settings_llm_loaded_models
            else 0
        )

        mc, lc, tc = st.columns([3, 1, 1])
        with mc:
            selected_model_option = st.selectbox(
                "Model *",
                options=model_options,
                index=default_model_index,
                key=f"settings_llm_model_select_{selected_preset}",
            )
        with lc:
            st.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)
            if st.button("🔄 Load", key="settings_load_models", use_container_width=True):
                if llm_api_key and llm_base_url:
                    try:
                        from pixelle_video.utils.llm_util import fetch_available_models  # type: ignore
                        with st.spinner("Loading models…"):
                            models = fetch_available_models(llm_api_key, llm_base_url)
                            st.session_state.settings_llm_loaded_models = models
                            st.success(f"Loaded {len(models)} models")
                            safe_rerun()
                    except Exception as e:
                        st.error(str(e))
                else:
                    st.warning("Fill in API Key and Base URL first.")
        with tc:
            st.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)
            if st.button("🔌 Test", key="settings_test_llm", use_container_width=True):
                if llm_api_key and llm_base_url:
                    try:
                        from pixelle_video.utils.llm_util import test_llm_connection  # type: ignore
                        with st.spinner("Testing…"):
                            ok, msg, count = test_llm_connection(llm_api_key, llm_base_url)
                            if ok:
                                st.success(f"✅ Connected — {count} models available")
                            else:
                                st.error(f"❌ {msg}")
                    except Exception as e:
                        st.error(str(e))
                else:
                    st.warning("Fill in API Key and Base URL first.")

        if selected_model_option == CUSTOM_OPT:
            llm_model = st.text_input(
                "Custom model name",
                value=default_model,
                key=f"settings_llm_custom_model_{selected_preset}",
            )
        else:
            llm_model = selected_model_option

        st.markdown("</div>", unsafe_allow_html=True)

        # Save button (LLM tab only)
        st.markdown("---")
        if st.button("💾 Save LLM Config", type="primary", use_container_width=True, key="settings_save_llm"):
            try:
                if not (llm_api_key and llm_base_url and llm_model):
                    st.error(tr("status.llm_config_incomplete"))
                else:
                    config_manager.set_llm_config(llm_api_key, llm_base_url, llm_model)
                    config_manager.save()
                    st.success("✅ LLM configuration saved!")
                    safe_rerun()
            except Exception as e:
                st.error(f"Save failed: {e}")

    # ───────────────────────────────────────────────────────────────
    # TAB 2: ComfyUI
    # ───────────────────────────────────────────────────────────────
    elif active_tab == "ComfyUI":
        st.markdown('<div class="settings-card">', unsafe_allow_html=True)
        st.markdown(
            '<div class="settings-section-title">🎨 ComfyUI / Local</div>',
            unsafe_allow_html=True,
        )

        comfyui_config = config_manager.get_comfyui_config()

        cu1, cu2 = st.columns(2)
        with cu1:
            comfyui_url = st.text_input(
                "ComfyUI URL",
                value=comfyui_config.get("comfyui_url", "http://127.0.0.1:8188"),
                help=tr("settings.comfyui.comfyui_url_help"),
                key="settings_comfyui_url",
            )
        with cu2:
            comfyui_api_key = st.text_input(
                "ComfyUI API Key",
                value=comfyui_config.get("comfyui_api_key", ""),
                type="password",
                help=tr("settings.comfyui.comfyui_api_key_help"),
                key="settings_comfyui_api_key",
            )

        if st.button("🔌 Test ComfyUI Connection", key="settings_test_comfyui"):
            try:
                import requests # type: ignore
                r = requests.get(f"{comfyui_url}/system_stats", timeout=5)
                if r.status_code == 200:
                    st.success("✅ ComfyUI is reachable!")
                else:
                    st.error(f"❌ ComfyUI returned status {r.status_code}")
            except Exception as e:
                st.error(f"❌ Cannot connect: {e}")

        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("---")
        if st.button("💾 Save ComfyUI Config", type="primary", use_container_width=True, key="settings_save_comfyui"):
            try:
                config_manager.set_comfyui_config(
                    comfyui_url=comfyui_url or None,
                    comfyui_api_key=comfyui_api_key or None,
                )
                config_manager.save()
                st.success("✅ ComfyUI configuration saved!")
                safe_rerun()
            except Exception as e:
                st.error(f"Save failed: {e}")

    # ───────────────────────────────────────────────────────────────
    # TAB 3: RunningHub Cloud
    # ───────────────────────────────────────────────────────────────
    elif active_tab == "RunningHub":
        st.markdown('<div class="settings-card">', unsafe_allow_html=True)
        st.markdown(
            '<div class="settings-section-title">☁️ RunningHub Cloud</div>',
            unsafe_allow_html=True,
        )

        comfyui_config = config_manager.get_comfyui_config()
        lang = get_language()
        rh_url = f"https://www.runninghub{'.cn' if lang == 'zh_CN' else '.ai'}/?inviteCode=bozpdlbj"

        runninghub_api_key = st.text_input(
            "RunningHub API Key",
            value=comfyui_config.get("runninghub_api_key", ""),
            type="password",
            help=tr("settings.comfyui.runninghub_api_key_help"),
            key="settings_rh_api_key",
        )
        st.caption(f"🔑 [Get RunningHub API Key]({rh_url})")

        rl1, rl2 = st.columns(2)
        with rl1:
            runninghub_concurrent_limit = st.number_input(
                "Concurrent Limit",
                min_value=1,
                max_value=10,
                value=comfyui_config.get("runninghub_concurrent_limit", 1),
                help=tr("settings.comfyui.runninghub_concurrent_limit_help"),
                key="settings_rh_concurrent",
            )
        with rl2:
            current_instance_type = comfyui_config.get("runninghub_instance_type") or ""
            instance_opts = [
                tr("settings.comfyui.runninghub_instance_24g") or "Standard (24G)",
                tr("settings.comfyui.runninghub_instance_48g") or "Plus (48G)",
            ]
            rh_instance_display = st.selectbox(
                "Instance Type",
                options=instance_opts,
                index=1 if current_instance_type == "plus" else 0,
                key="settings_rh_instance",
            )
        runninghub_48g_enabled = rh_instance_display == instance_opts[1]
        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("---")
        if st.button("💾 Save RunningHub Config", type="primary", use_container_width=True, key="settings_save_rh"):
            try:
                instance_type = "plus" if runninghub_48g_enabled else ""
                config_manager.set_comfyui_config(
                    runninghub_api_key=runninghub_api_key or None,
                    runninghub_concurrent_limit=int(runninghub_concurrent_limit),
                    runninghub_instance_type=instance_type,
                )
                config_manager.save()
                st.success("✅ RunningHub configuration saved!")
                safe_rerun()
            except Exception as e:
                st.error(f"Save failed: {e}")

    # ───────────────────────────────────────────────────────────────
    # TAB 4: Chainhub API
    # ───────────────────────────────────────────────────────────────
    elif active_tab == "Chainhub":
        st.markdown('<div class="settings-card">', unsafe_allow_html=True)
        st.markdown(
            '<div class="settings-section-title">⚡ Chainhub API</div>',
            unsafe_allow_html=True,
        )
        chainhub_config = config_manager.get_chainhub_config()
        chainhub_api_key = st.text_input(
            "Chainhub API Key (Image Gen)",
            value=chainhub_config.get("chainhub_api_key", ""),
            type="password",
            help="API key for generate.chainhub.tech (image generation). Leave blank if not used.",
            key="settings_chainhub_api_key",
        )
        veo_api_key = st.text_input(
            "Veo API Key (Video Gen) 🎥",
            value=chainhub_config.get("veo_api_key", ""),
            type="password",
            help="API key for api.chainhub.tech (Veo 3.1 video generation). Different from Image Gen key.",
            key="settings_veo_api_key",
        )
        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("---")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("💾 Save Chainhub Config", type="primary", use_container_width=True, key="settings_save_chainhub"):
                try:
                    config_manager.set_chainhub_config(chainhub_api_key, veo_api_key=veo_api_key)
                    config_manager.save()
                    st.success("✅ Chainhub configuration saved!")
                    safe_rerun()
                except Exception as e:
                    st.error(f"Save failed: {e}")
        with col2:
            if st.button("🔄 Reset to Defaults", use_container_width=True, key="settings_reset"):
                from pixelle_video.config.schema import PixelleVideoConfig # type: ignore
                config_manager.config = PixelleVideoConfig()
                config_manager.save()
                st.success("Configuration reset to defaults.")
                safe_rerun()


if __name__ == "__main__":
    main()
else:
    main()
