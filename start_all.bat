@echo off
chcp 65001 >nul 2>&1

echo =========================================================
echo  Setting up local ComfyUI (CPU Mode) for Pixelle-Video
echo =========================================================
echo.

IF NOT EXIST "ComfyUI" (
    echo Downloading ComfyUI...
    git clone https://github.com/comfyanonymous/ComfyUI.git
)

echo Installing ComfyUI dependencies...
cd ComfyUI
call uv pip install -r requirements.txt
cd ..

SET MODEL_FILE="ComfyUI\models\checkpoints\dreamshaper_8.safetensors"
IF NOT EXIST "%MODEL_FILE%" (
    echo Downloading AI Image Model (DreamShaper v8)...
    curl -L -o "%MODEL_FILE%" https://civitai.com/api/download/models/128713
)

echo.
echo =========================================================
echo  Starting servers...
echo =========================================================

echo Starting ComfyUI (CPU Mode) on port 8188...
cd ComfyUI
start /B uv run python main.py --cpu
cd ..

echo Waiting for ComfyUI to initialize...
timeout /t 5 /nobreak >nul

echo Starting Pixelle-Video Web UI on port 8501...
echo Simply open: http://localhost:8501
uv run streamlit run web/app.py
