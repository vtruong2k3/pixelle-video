import os
import time
from pathlib import Path
from typing import Any

import streamlit as st  # type: ignore
from loguru import logger  # type: ignore
import httpx  # type: ignore
from web.i18n import tr, get_language  # type: ignore
from web.pipelines.base import PipelineUI, register_pipeline_ui  # type: ignore
from web.components.content_input import render_version_info  # type: ignore
from web.utils.async_helpers import run_async  # type: ignore
from web.utils.streamlit_helpers import check_and_warn_selfhost_workflow  # type: ignore
from pixelle_video.config import config_manager  # type: ignore
from pixelle_video.utils.os_util import create_task_output_dir  # type: ignore


class ImageToVideoPipelineUI(PipelineUI):
    """
    UI for the Image To Video Video Generation Pipeline.
    Supports:
      - RunningHub workflows (workflow_id based)
      - Chainhub Veo 3.1 Fast (veo_3_1-fast / veo3.1-fast-components)
    """
    name = "image_to_video"
    icon = "🎥"

    @property
    def display_name(self):
        return tr("pipeline.i2v.name")

    @property
    def description(self):
        return tr("pipeline.i2v.description")

    def render(self, pixelle_video: Any):
        left_col, right_col = st.columns([1, 1])

        with left_col:
            asset_params = self.render_audio_visual_input(pixelle_video)
            render_version_info()

        with right_col:
            self._render_output_preview(pixelle_video, asset_params)

    # ------------------------------------------------------------------
    # Left column: inputs
    # ------------------------------------------------------------------

    def render_audio_visual_input(self, pixelle_video) -> dict:
        with st.container(border=True):
            st.markdown(f"**{tr('i2v.video_generation')}**")

            with st.expander(tr("help.feature_description"), expanded=False):
                st.markdown(f"**{tr('help.what')}**")
                st.markdown(tr("i2v.assets.image_what"))
                st.markdown(f"**{tr('help.how')}**")
                st.markdown(tr("i2v.assets.how"))

            # --- Workflow selector ---
            workflows = self._list_i2v_workflows()
            workflow_options = [wf["display_name"] for wf in workflows]
            workflow_keys    = [wf["key"] for wf in workflows]

            workflow_display = st.selectbox(
                tr("i2v.workflow_select"),
                workflow_options if workflow_options else ["No workflow found"],
                index=0,
                label_visibility="collapsed",
                key="i2v_workflow_select",
            )

            selected_cfg = None
            workflow_key = None
            if workflow_options:
                idx = workflow_options.index(workflow_display)
                workflow_key = workflow_keys[idx]
                selected_cfg = workflows[idx].get("config", {})

            # Show badge for Veo 3.1 workflows
            if selected_cfg and selected_cfg.get("source") == "chainhub_veo":
                model_name = selected_cfg.get("model", "veo_3_1-fast")
                max_images = selected_cfg.get("max_images", 1)
                st.info(
                    f"🚀 **Veo 3.1 Fast** — model: `{model_name}`\n\n"
                    f"Upload tối đa **{max_images} ảnh** làm tham chiếu."
                )
            else:
                check_and_warn_selfhost_workflow(workflow_key)

            # --- Image uploader (max determined by workflow) ---
            max_imgs = selected_cfg.get("max_images", 1) if selected_cfg else 1
            accept_multiple = max_imgs > 1

            uploaded_files = st.file_uploader(
                tr("i2v.assets.upload"),
                type=["jpg", "jpeg", "png", "webp"],
                accept_multiple_files=accept_multiple,
                help=tr("i2v.assets.upload_help"),
                key="material_files",
            )

            # Normalise to list
            if uploaded_files is None:
                uploaded_files = []
            elif not isinstance(uploaded_files, list):
                uploaded_files = [uploaded_files]

            # Limit to max_images
            uploaded_files = uploaded_files[:max_imgs]

            # Save uploaded files
            asset_paths = []
            if uploaded_files:
                import uuid
                session_id = str(uuid.uuid4()).replace("-", "")[:12]
                temp_dir = Path(f"temp/assets_{session_id}")
                temp_dir.mkdir(parents=True, exist_ok=True)

                for uf in uploaded_files:
                    fp = temp_dir / uf.name
                    fp.write_bytes(uf.getbuffer())
                    asset_paths.append(str(fp.absolute()))

                st.success(tr("i2v.assets.character_sucess"))

                with st.expander(tr("i2v.assets.preview"), expanded=True):
                    cols = st.columns(min(3, len(uploaded_files)))
                    for i, (uf, path) in enumerate(zip(uploaded_files, asset_paths)):
                        ext = Path(path).suffix.lower()
                        if ext in [".jpg", ".jpeg", ".png", ".webp"]:
                            with cols[i % 3]:
                                st.image(uf, caption=uf.name, use_container_width=True)
            else:
                st.info(tr("i2v.assets.character_empty_hint"))

            # --- Prompt ---
            prompt_text = st.text_area(
                tr("i2v.input_text"),
                placeholder=tr("i2v.input.topic_placeholder"),
                height=200,
                help=tr("input.text_help_audio"),
                key="audio_box",
            )

            return {
                "audio_assets": asset_paths,
                "prompt_text": prompt_text,
                "workflow_key": workflow_key,
                "workflow_config": selected_cfg or {},
            }

    # ------------------------------------------------------------------
    # Right column: generation & preview
    # ------------------------------------------------------------------

    def _render_output_preview(self, pixelle_video: Any, video_params: dict):
        with st.container(border=True):
            st.markdown(f"**{tr('section.video_generation')}**")

            if not config_manager.validate():
                st.warning(tr("settings.not_configured"))

            audio_assets  = video_params.get("audio_assets", [])
            prompt_text   = video_params.get("prompt_text", "")
            workflow_key  = video_params.get("workflow_key")
            workflow_cfg  = video_params.get("workflow_config", {})

            if not audio_assets:
                st.info(tr("i2v.assets.image_warning"))
                st.button(tr("btn.generate"), type="primary", use_container_width=True,
                          disabled=True, key="i2v_gen_disabled_assets")
                return

            if not prompt_text:
                st.info(tr("i2v.assets.prompt_warning"))
                st.button(tr("btn.generate"), type="primary", use_container_width=True,
                          disabled=True, key="i2v_gen_disabled_prompt")
                return

            if st.button(tr("btn.generate"), type="primary", use_container_width=True, key="i2v_generate"):
                if not config_manager.validate():
                    st.error(tr("settings.not_configured"))
                    st.stop()

                progress_bar = st.progress(0)
                status_text  = st.empty()
                start_time   = time.time()

                try:
                    is_chainhub = workflow_cfg.get("source") == "chainhub"

                    if is_chainhub:
                        final_video_path = run_async(
                            self._generate_veo(
                                audio_assets, prompt_text, workflow_cfg,
                                progress_bar, status_text,
                            )
                        )
                    else:
                        final_video_path = run_async(
                            self._generate_runninghub(
                                pixelle_video, audio_assets, prompt_text, workflow_key,
                                progress_bar, status_text,
                            )
                        )

                    total_time = time.time() - start_time
                    progress_bar.progress(100)
                    status_text.text(tr("status.success"))

                    st.success(tr("status.video_generated", path=final_video_path))
                    st.markdown("---")

                    if os.path.exists(final_video_path):
                        file_size_mb = os.path.getsize(final_video_path) / (1024 * 1024)
                        st.caption(
                            f"⏱️ {tr('info.generation_time')} {total_time:.1f}s   "
                            f"📦 {file_size_mb:.2f} MB"
                        )
                        st.markdown("---")
                        st.video(final_video_path)

                        with open(final_video_path, "rb") as vf:
                            label = "⬇️ 下载视频" if get_language() == "zh_CN" else "⬇️ Download Video"
                            st.download_button(
                                label=label,
                                data=vf.read(),
                                file_name=os.path.basename(final_video_path),
                                mime="video/mp4",
                                use_container_width=True,
                            )
                    else:
                        st.error(tr("status.video_not_found", path=final_video_path))

                except Exception as e:
                    logger.exception(e)
                    status_text.text("")
                    progress_bar.empty()
                    st.error(tr("status.error", error=str(e)))
                    st.stop()

    # ------------------------------------------------------------------
    # Generation backends
    # ------------------------------------------------------------------

    async def _generate_veo(
        self,
        asset_paths: list,
        prompt_text: str,
        workflow_cfg: dict,
        progress_bar,
        status_text,
    ) -> str:
        """Generate video using Chainhub API (Veo 3.1, Sora-2, Grok, etc.)."""
        from pixelle_video.services.veo_video_service import ChainhubVideoService  # type: ignore

        # Get Chainhub Veo API key from config (separate from image gen key)
        cfg = config_manager.config
        api_key = cfg.chainhub.veo_api_key if cfg.chainhub else ""
        if not api_key:
            raise ValueError(
                "Chainhub Veo API key not configured. "
                "Go to ⚙️ Settings → Chainhub → 'Veo API Key (Video Gen)' and enter your key."
            )

        model = workflow_cfg.get("model", "unknown")

        status_text.text(f"📤 Đang upload ảnh lên CDN...")
        progress_bar.progress(10)

        task_dir, task_id = create_task_output_dir()
        output_path = os.path.join(task_dir, "final.mp4")

        status_text.text(f"🚀 Đang gửi task | model: {model}...")
        progress_bar.progress(20)

        svc = ChainhubVideoService(api_key=api_key)
        local_path = await svc.generate(
            prompt=prompt_text,
            local_image_paths=asset_paths,
            output_path=output_path,
            workflow_config=workflow_cfg,
        )

        progress_bar.progress(95)
        return local_path


    async def _generate_runninghub(
        self,
        pixelle_video,
        asset_paths: list,
        prompt_text: str,
        workflow_key: str,
        progress_bar,
        status_text,
    ) -> str:
        """Generate video using RunningHub ComfyKit workflow (original behaviour)."""
        import json

        status_text.text(tr("progress.generation"))
        progress_bar.progress(10)

        image_path = asset_paths[0]
        prompt     = prompt_text

        workflow_path = Path("workflows") / workflow_key
        if not workflow_path.exists():
            raise Exception(f"The workflow file does not exist: {workflow_path}")

        with open(workflow_path, "r", encoding="utf-8") as f:
            workflow_config = json.load(f)

        workflow_params = {"image": image_path, "prompt": prompt}

        kit = await pixelle_video._get_or_create_comfykit()

        if workflow_config.get("source") == "runninghub" and "workflow_id" in workflow_config:
            workflow_input = workflow_config["workflow_id"]
        else:
            workflow_input = str(workflow_path)

        video_result = await kit.execute(workflow_input, workflow_params)

        generated_video_url = None
        if hasattr(video_result, "videos") and video_result.videos:
            generated_video_url = video_result.videos[0]
        elif hasattr(video_result, "outputs") and video_result.outputs:
            for node_id, node_output in video_result.outputs.items():
                if isinstance(node_output, dict) and "videos" in node_output:
                    videos = node_output["videos"]
                    if videos:
                        generated_video_url = videos[0]
                        break

        if not generated_video_url:
            raise Exception("The workflow did not return a video. Please check the workflow configuration.")

        task_dir, _ = create_task_output_dir()
        final_video_path = os.path.join(task_dir, "final.mp4")

        timeout = httpx.Timeout(300.0)
        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.get(generated_video_url)
            response.raise_for_status()
            with open(final_video_path, "wb") as f:
                f.write(response.content)

        progress_bar.progress(95)
        return final_video_path

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _list_i2v_workflows() -> list:
        """Scan workflows/ directories for i2v_*.json files and return metadata."""
        result = []
        # Now includes 'chainhub' as a new source folder
        for source in ("runninghub", "selfhost", "chainhub"):
            dir_path = os.path.join("workflows", source)
            if not os.path.isdir(dir_path):
                continue
            for fname in sorted(os.listdir(dir_path)):
                if fname.startswith("i2v_") and fname.endswith(".json"):
                    key = f"{source}/{fname}"
                    fp  = os.path.join(dir_path, fname)
                    cfg = {}
                    try:
                        import json
                        with open(fp, "r") as f:
                            cfg = json.load(f)
                    except Exception:
                        pass

                    # Build a human-readable display name
                    description = cfg.get("description", "")
                    source_label = {"runninghub": "RunningHub", "selfhost": "Selfhost", "chainhub": "Chainhub"}.get(source, source)
                    if description:
                        display = f"🚀 {description} [{source_label}]"
                    else:
                        display = f"{fname} - {source_label}"

                    result.append({
                        "key": key,
                        "display_name": display,
                        "config": cfg,
                    })
        return result


register_pipeline_ui(ImageToVideoPipelineUI)
