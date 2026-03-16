# 🎬 Phân Tích Chi Tiết Dự Án Pixelle-Video

## Tổng Quan

**Pixelle-Video** là nền tảng tạo video AI tự động end-to-end — người dùng chỉ cần nhập một đoạn văn bản/chủ đề, hệ thống sẽ tự động:
- Tạo kịch bản narration bằng LLM
- Tổng hợp giọng nói (TTS)
- Tạo hình ảnh/video AI (ComfyUI/RunningHub)
- Ghép khung hình từ HTML template
- Xuất video hoàn chỉnh có nhạc nền

---

## 1. Kiến Trúc Tổng Thể

```
┌─────────────────────────────────────────┐
│        Người dùng (Browser)             │
└──────────────────┬──────────────────────┘
                   │ HTTP :8501
┌──────────────────▼──────────────────────┐
│    Web UI Layer — Streamlit             │
│    web/app.py → 3 Pages                 │
│    ├── 🎬 Home  (tạo video)            │
│    ├── 📚 History (xem lịch sử)        │
│    └── ⚙️ Settings (cài đặt)           │
└──────────────────┬──────────────────────┘
                   │ Python function call
┌──────────────────▼──────────────────────┐
│   API Layer — FastAPI (uvicorn :8000)   │
│   api/app.py → 9 Routers               │
│   /api/video, /api/llm, /api/tts ...   │
└──────────────────┬──────────────────────┘
                   │ async service calls
┌──────────────────▼──────────────────────┐
│   Core Engine — pixelle_video           │
│   PixelleVideoCore (service.py)         │
│   ├── LLMService   (OpenAI SDK)        │
│   ├── TTSService   (edge-tts / ComfyUI)│
│   ├── MediaService (ComfyKit)          │
│   ├── VideoService (ffmpeg-python)     │
│   ├── FrameProcessor                   │
│   └── Pipelines:                       │
│       ├── StandardPipeline             │
│       ├── CustomPipeline               │
│       └── AssetBasedPipeline           │
└──────────────────┬──────────────────────┘
                   │ HTTP :8188
┌──────────────────▼──────────────────────┐
│   ComfyUI Server (local/cloud)          │
│   Image Gen, Video Gen, TTS workflows  │
└─────────────────────────────────────────┘
```

---

## 2. Luồng Khởi Động Hệ Thống

**File:** [start_all.sh](file:///home/vtruong2k3/workspace/Pixelle-Video/start_all.sh)

| Bước | Hành động | Công cụ |
|------|-----------|---------|
| 1 | Clone ComfyUI (nếu chưa có) | `git clone` |
| 2 | Cài dependencies ComfyUI | `uv pip install` |
| 3 | Tải model AI (DreamShaper v8) | `wget` từ CivitAI |
| 4 | Khởi động ComfyUI CPU mode ở port **8188** | `python main.py --cpu` |
| 5 | Khởi động Streamlit Web UI ở port **8501** | `uv run streamlit run web/app.py` |

> **Lưu ý:** FastAPI server ([api/app.py](file:///home/vtruong2k3/workspace/Pixelle-Video/api/app.py)) có thể chạy riêng biệt trên port **8000** cho API access trực tiếp.

---

## 3. Web UI Layer (Streamlit)

**Entry point:** [web/app.py](file:///home/vtruong2k3/workspace/Pixelle-Video/web/app.py) — dùng `st.navigation()` để quản lý 3 trang.

### 3.1 Trang Home (`pages/1_🎬_Home.py`)

```
main()
  ├── init_session_state()     # Khởi tạo session variables
  ├── init_i18n()              # Load ngôn ngữ (vi/en)
  ├── render_sidebar()         # Render sidebar navigation + chọn pipeline
  ├── get_pixelle_video()      # Lấy PixelleVideoCore singleton
  └── pipeline.render(pixelle_video)  # Render UI pipeline đã chọn
```

**Các Pipeline UI có trong `web/pipelines/`:**

| File | Pipeline UI | Chức năng |
|------|-------------|-----------|
| `standard.py` | Standard | Tạo video từ chủ đề bằng LLM |
| `asset_based.py` | Asset-Based | Upload ảnh/video sẵn có |
| `digital_human.py` | Digital Human | Avatar AI nói chuyện |
| `i2v.py` | Image-to-Video | Ảnh → Video chuyển động |
| `action_transfer.py` | Action Transfer | Chuyển chuyển động |

**Công nghệ:**
- `streamlit` — Framework UI web, server-side rendering
- `web/i18n/` — Hệ thống đa ngôn ngữ (Vietnamese/English)
- `web/components/dark_theme.py` — Custom CSS dark theme inject vào Streamlit
- `web/state/session.py` — Quản lý `st.session_state`

---

## 4. API Layer (FastAPI)

**Entry point:** `api/app.py` — chạy bằng `uvicorn`.

### 4.1 Application Lifecycle

```python
@asynccontextmanager
async def lifespan(app):
    await task_manager.start()  # Khởi động task queue
    yield
    await task_manager.stop()   # Dừng workers
    await shutdown_pixelle_video()  # Giải phóng ComfyKit session
```

### 4.2 Các Routers

| Router | Prefix | Chức năng |
|--------|--------|-----------|
| `health` | `/health` | Kiểm tra trạng thái server |
| `llm` | `/api/llm` | Gọi LLM trực tiếp |
| `tts` | `/api/tts` | Text-to-Speech |
| `image` | `/api/image` | Tạo ảnh AI |
| `content` | `/api/content` | Tạo narration từ chủ đề |
| `video` | `/api/video` | Tạo video (sync/async) |
| `tasks` | `/api/tasks` | Theo dõi tiến trình task |
| `files` | `/api/files` | Truy cập file output |
| `resources` | `/api/resources` | Tài nguyên (templates, voices...) |
| `frame` | `/api/frame` | Render frame đơn lẻ |

### 4.3 Luồng Tạo Video Qua API

**Sync Mode** (`POST /api/video/generate/sync`):
```
Client → POST request
  ↓
Đọc meta size từ HTML template
  ↓
Gọi pixelle_video.generate_video(**params)
  ↓ (blocking - chờ hoàn thành)
Trả về { video_url, duration, file_size }
```

**Async Mode** (`POST /api/video/generate/async`):
```
Client → POST request
  ↓
task_manager.create_task()        # Tạo task ID
  ↓
task_manager.execute_task()       # Chạy background
  ↓ (non-blocking)
Trả về { task_id } ngay lập tức
  ↓
Client polling: GET /api/tasks/{task_id}
  ↓ (khi completed)
Lấy video_url từ task result
```

**Công nghệ:**
- `FastAPI` — Web framework async hiệu suất cao
- `uvicorn` — ASGI server
- `loguru` — Logging
- CORS middleware — Cross-origin request support

---

## 5. Core Engine (`pixelle_video/`)

### 5.1 PixelleVideoCore (`service.py`)

Singleton object `pixelle_video` — đây là điểm trung tâm của toàn bộ hệ thống.

```python
pixelle_video = PixelleVideoCore()

# Sau khi initialize():
pixelle_video.llm          → LLMService
pixelle_video.tts          → TTSService
pixelle_video.media        → MediaService
pixelle_video.video        → VideoService
pixelle_video.frame_processor → FrameProcessor
pixelle_video.persistence  → PersistenceService
pixelle_video.history      → HistoryManager
pixelle_video.pipelines    → { "standard", "custom", "asset_based" }
```

**ComfyKit lazy initialization:**
- Không khởi tạo ngay lúc `__init__`
- Tạo lần đầu khi có request thực sự
- Tự động recreate nếu config thay đổi (hash-based detection)

---

## 6. Luồng Tạo Video — StandardPipeline (Chi Tiết)

**File:** `pixelle_video/pipelines/standard.py`

Đây là pipeline mặc định, kế thừa `LinearVideoPipeline` (Template Method Pattern).

```
StandardPipeline.__call__(text, **params)
│
├─ Step 1: setup_environment()
│   ├── Tạo task directory riêng biệt (output/YYYYMMDD_HHMMSS_xxxx/)
│   └── Xác định đường dẫn output video
│   [Công cụ: pathlib, os, uuid]
│
├─ Step 2: generate_content()
│   ├── Mode "generate": LLM tạo narrations từ topic
│   │   └── generate_narrations_from_topic(llm, topic, n_scenes=5)
│   └── Mode "fixed": Tách script thành các đoạn
│       └── split_narration_script(text, split_mode="paragraph")
│   [Công cụ: LLMService → OpenAI SDK → gpt-4o]
│
├─ Step 3: determine_title()
│   ├── Dùng title từ tham số (nếu có)
│   └── Hoặc LLM tự tạo: generate_title(llm, text)
│   [Công cụ: LLMService]
│
├─ Step 4: plan_visuals()
│   ├── Phân tích template type (image/video/static)
│   ├── Nếu cần media: LLM tạo image prompts cho mỗi narration
│   │   └── generate_image_prompts(llm, narrations)
│   └── Nếu static template: bỏ qua (tiết kiệm cost)
│   [Công cụ: LLMService, template_util]
│
├─ Step 5: initialize_storyboard()
│   ├── Tạo StoryboardConfig (TTS mode, voice, FPS, template...)
│   ├── Tạo Storyboard object
│   └── Tạo StoryboardFrame cho từng cặp (narration, image_prompt)
│   [Công cụ: Pydantic models]
│
├─ Step 6: produce_assets()  ← CORE PROCESSING
│   ├── RunningHub mode: xử lý song song (asyncio.Semaphore)
│   └── Local/ComfyUI mode: xử lý tuần tự
│   └── Mỗi frame → FrameProcessor (xem mục 6.1)
│   [Công cụ: asyncio, ComfyKit, edge-tts, ffmpeg]
│
├─ Step 7: post_production()
│   ├── Nối tất cả video segments thành 1 video
│   ├── Thêm nhạc nền BGM (loop/once mode)
│   └── Copy sang output_path nếu có chỉ định
│   [Công cụ: VideoService → ffmpeg-python]
│
└─ Step 8: finalize()
    ├── Tạo VideoGenerationResult
    ├── Lưu metadata JSON (task_id, duration, paths...)
    └── Lưu storyboard JSON
    [Công cụ: PersistenceService, json]
```

### 6.1 FrameProcessor — Xử Lý Từng Frame

**File:** `pixelle_video/services/frame_processor.py`

Mỗi frame đi qua 4 bước:

```
FrameProcessor(frame, storyboard, config)
│
├─ Sub-step 1: _step_generate_audio()
│   ├── Local mode: edge-tts (Microsoft TTS, chạy offline)
│   │   └── Tham số: voice (e.g. "zh-CN-YunjianNeural"), speed
│   └── ComfyUI mode: ComfyKit workflow (TTS workflow)
│   → Output: frame.audio_path (.mp3/.wav)
│   → Đo duration bằng ffmpeg.probe()
│   [Công cụ: edge-tts / ComfyKit, ffmpeg-python]
│
├─ Sub-step 2: _step_generate_media()
│   ├── Xác định media type từ workflow name
│   │   └── "video_" trong tên → video workflow
│   ├── Tạo ảnh: ComfyKit → ComfyUI image workflow
│   └── Tạo video: ComfyKit → ComfyUI video workflow
│       └── Truyền duration từ audio để đồng bộ
│   → Output: frame.image_path hoặc frame.video_path
│   [Công cụ: ComfyKit, httpx (download), ComfyUI server]
│
├─ Sub-step 3: _step_compose_frame()
│   ├── Load HTML template (e.g. 1080x1920/default.html)
│   ├── Inject: title, narration text, image/video background
│   ├── Render HTML → PNG bằng headless Chrome (Playwright)
│   └── Với video media: render PNG overlay trong suốt
│   → Output: frame.composed_image_path (.png)
│   [Công cụ: HTMLFrameGenerator, Playwright/Chromium, Jinja2]
│
└─ Sub-step 4: _step_create_video_segment()
    ├── Image media: image_to_video + merge_audio
    └── Video media:
        ├── overlay_image_on_video (HTML overlay lên video)
        └── merge_audio_video (replace audio với narration)
    → Output: frame.video_segment_path (.mp4)
    [Công cụ: VideoService → ffmpeg-python]
```

---

## 7. Services Chi Tiết

| Service | File | Công nghệ | Chức năng |
|---------|------|-----------|-----------|
| **LLMService** | `llm_service.py` | `openai` SDK, async | Gọi GPT-4o để tạo narration, title, image prompts |
| **TTSService** | `tts_service.py` | `edge-tts`, ComfyKit | Text → Audio. Local: edge-tts offline. Cloud: ComfyUI workflow |
| **MediaService** | `media.py` | ComfyKit, `httpx` | Gọi ComfyUI tạo ảnh/video, download kết quả |
| **VideoService** | `video.py` | `ffmpeg-python` | Tạo video từ ảnh, nối video, overlay, thêm BGM |
| **FrameProcessor** | `frame_processor.py` | Tổng hợp | Orchestrate 4 bước xử lý mỗi frame |
| **HTMLFrameGenerator** | `frame_html.py` | Playwright, Jinja2 | Render HTML template → PNG |
| **PersistenceService** | `persistence.py` | `json`, filesystem | Lưu metadata, storyboard JSON vào `output/` |
| **HistoryManager** | `history_manager.py` | PersistenceService | Quản lý lịch sử các video đã tạo |
| **ImageAnalysisService** | `image_analysis.py` | OpenAI Vision | Phân tích nội dung ảnh bằng GPT-4o vision |
| **VideoAnalysisService** | `video_analysis.py` | OpenAI Vision | Phân tích nội dung video |

---

## 8. Cấu Hình (`config.yaml`)

```yaml
project_name: Pixelle-Video
llm:
  api_key: <API_KEY>       # OpenAI-compatible API key
  base_url: https://...    # Endpoint (OpenAI / ChainHub / local Ollama)
  model: gpt-4o            # Model LLM sử dụng
comfyui:
  comfyui_url: http://127.0.0.1:8188   # ComfyUI local server
  runninghub_api_key: null              # RunningHub cloud (optional)
  runninghub_concurrent_limit: 1        # Số frame xử lý song song
  tts:
    inference_mode: local               # "local" hoặc "comfyui"
    local:
      voice: zh-CN-YunjianNeural        # Edge-TTS voice
      speed: 1.2
  image:
    prompt_prefix: "Minimalist black-and-white..."  # Style prefix cho AI
template:
  default_template: 1080x1920/default.html
```

**Hot-reload config:** `config_manager.config` được reload mỗi lần gọi `_get_comfykit_config()` — không cần restart để thay đổi cài đặt.

---

## 9. Luồng Dữ Liệu Output

```
output/
└── 20251205_233630_c939/      ← task_id = timestamp + random
    ├── frame_0_audio.mp3       ← TTS audio frame 0
    ├── frame_0_image.png       ← AI generated image frame 0
    ├── frame_0_composed.png    ← HTML rendered frame 0
    ├── frame_0_segment.mp4     ← Video segment frame 0
    ├── frame_1_audio.mp3
    ├── ...
    ├── final.mp4               ← Video hoàn chỉnh
    ├── metadata.json           ← Task metadata
    └── storyboard.json         ← Storyboard data
```

---

## 10. Stack Công Nghệ Tổng Hợp

| Tầng | Công nghệ | Phiên bản |
|------|-----------|-----------|
| **Web UI** | Streamlit | latest |
| **API Server** | FastAPI + Uvicorn | latest |
| **LLM** | OpenAI SDK (gpt-4o) | latest |
| **TTS Local** | edge-tts | Microsoft Neural TTS |
| **TTS/Image/Video Cloud** | ComfyKit → ComfyUI | custom integration |
| **Image Gen** | ComfyUI + DreamShaper v8 | Stable Diffusion 1.5-based |
| **Video Processing** | ffmpeg-python | FFmpeg wrapper |
| **Frame Rendering** | Playwright + Chromium | Headless browser |
| **HTML Templates** | Jinja2 | Template engine |
| **Package Manager** | uv | Fast Python package manager |
| **Containerization** | Docker Compose | dev/prod deployment |
| **Logging** | loguru | Structured logging |
| **HTTP Client** | httpx | Async HTTP |
| **Data Models** | Pydantic | Validation & serialization |
