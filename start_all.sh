#!/bin/bash
# Script to install and run ComfyUI and Pixelle-Video on Linux

echo "========================================================="
echo "🚀 Setting up local ComfyUI (CPU Mode) for Pixelle-Video"
echo "========================================================="
echo ""

# 1. Check if ComfyUI exists, download if not
if [ ! -d "ComfyUI" ]; then
    echo "📥 Downloading ComfyUI..."
    git clone https://github.com/comfyanonymous/ComfyUI.git
else
    echo "✅ ComfyUI already downloaded"
fi

# 2. Install ComfyUI dependencies
echo "📦 Installing ComfyUI dependencies..."
cd ComfyUI
uv pip install -r requirements.txt
cd ..

# 3. Download a lightweight SD 1.5 model (DreamShaper) for CPU rendering
MODEL_FILE="ComfyUI/models/checkpoints/dreamshaper_8.safetensors"
if [ ! -f "$MODEL_FILE" ]; then
    echo "📥 Downloading AI Image Model (DreamShaper v8)... This might take a few minutes."
    wget -q --show-progress -O "$MODEL_FILE" https://civitai.com/api/download/models/128713
else
    echo "✅ AI Image Model already downloaded"
fi

echo ""
echo "========================================================="
echo "🚀 Starting servers..."
echo "========================================================="

# Stop existing processes on these ports if any
echo "🧹 Cleaning up old processes..."
fuser -k 8188/tcp 2>/dev/null
fuser -k 8501/tcp 2>/dev/null

# 4. Start ComfyUI in background (CPU Mode)
echo "▶️ Starting ComfyUI (CPU Mode) on port 8188..."
cd ComfyUI
uv run python main.py --cpu > comfyui_log.txt 2>&1 &
cd ..

# Wait 5 seconds for ComfyUI to initialize
echo "⏳ Waiting for ComfyUI to initialize..."
sleep 5

# 5. Start Pixelle-Video Web UI
echo "▶️ Starting Pixelle-Video Web UI on port 8501..."
echo "👉 Simply open: http://localhost:8501"
echo "⛔ Press Ctrl+C in this terminal to stop everything."

# Run Streamlit directly, block until user stops
uv run streamlit run web/app.py
