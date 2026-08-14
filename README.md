# SonicSplit AI

[中文](#中文) | [English](#english)

![SonicSplit AI GUI](assets/shot.png)

<a name="中文"></a>
## 🇨🇳 中文

**SonicSplit AI** 是一个强大的本地 AI 音频分轨工具，拥有现代化的 Web 界面。它使用最先进的 Demucs 和 RoFormer 模型，能够将音频高保真地分离为 6 个独立的音轨（人声、鼓组、贝斯、吉他、钢琴、其他）。

### 功能特性

- **高保真分轨**: 支持使用 `htdemucs_6s` 模型进行 6 音轨分离（人声、鼓、贝斯、吉他、钢琴、其他）。
- **GPU 加速**: 完美支持 NVIDIA GPU (CUDA) 加速，大幅提升推理速度。
- **实时进度展示**: 通过 WebSocket 提供带有进度环和详细日志的可视化反馈。
- **多格式支持**: 支持导出 MP3、WAV 或 FLAC 格式的分轨文件。
- **交互式播放器**: 内置多轨播放器，支持独奏 (Solo)/静音 (Mute)、音量调节以及实时频谱可视化。
- **现代化 UI**: 灵感来源于 Ableton Live 等专业 DAW 的深色模式界面。
- **隐私优先**: 所有处理均在本地机器上完成，无需上传音频到云端。

### 环境要求

- Python 3.9+
- Node.js 16+
- NVIDIA 显卡（推荐）并安装 CUDA，或 Apple Silicon Mac（自动使用 MPS 加速）

### 安装指南

#### 后端 (Backend)

1.  进入 `backend` 目录（或项目根目录）：
    ```bash
    cd backend
    ```
2.  安装依赖：
    ```bash
    pip install -r requirements.txt
    ```
    *注意：如需 GPU 加速，请确保安装了支持 CUDA 的 PyTorch 版本。*

    macOS（Apple Silicon）请改用：
    ```bash
    pip install -r requirements-macos.txt
    ```
    *`requirements.txt` 中的 `audio-separator[gpu]` 依赖 onnxruntime-gpu，macOS 上没有对应的安装包，会导致安装失败。macOS 版会自动启用 MPS（Apple GPU）和 CoreML 加速，无需额外配置。需要 arm64 原生 Python 3.10+（PyTorch 已不再提供 Intel Mac 安装包）。*

#### 前端 (Frontend)

1.  进入 `frontend` 目录：
    ```bash
    cd frontend
    ```
2.  安装依赖：
    ```bash
    npm install
    ```

### 使用说明

1.  启动后端服务：
    ```bash
    # 在项目根目录下运行
    python -m uvicorn backend.main:app --reload
    ```
2.  启动前端服务：
    ```bash
    # 在 frontend 目录下运行
    npm run dev
    ```
3.  在浏览器中打开 `http://localhost:5173`。

### 模型管理

首次使用时，模型文件会自动下载到 `backend/models` 目录中。

---

<a name="english"></a>
## 🇬🇧 English

**SonicSplit AI** is a powerful local AI audio splitter with a modern Web GUI, capable of separating audio into 6 stems (Vocals, Drums, Bass, Guitar, Piano, Other) using state-of-the-art Demucs and RoFormer models.

### Features

- **High Fidelity Separation**: Supports 6-stem separation (Vocals, Drums, Bass, Guitar, Piano, Other) using `htdemucs_6s`.
- **GPU Acceleration**: Fully supports CUDA for fast inference on NVIDIA GPUs.
- **Real-time Progress**: Visual feedback with progress ring and detailed logs via WebSockets.
- **Multi-Format Support**: Export separated tracks as MP3, WAV, or FLAC.
- **Interactive Player**: Built-in multi-track player with solo/mute controls, volume adjustment, and spectrum visualization.
- **Modern UI**: Dark mode interface inspired by professional DAWs like Ableton Live.
- **Privacy First**: All processing happens locally on your machine. No audio is uploaded to the cloud.

### Requirements

- Python 3.9+
- Node.js 16+
- NVIDIA GPU (Recommended) with CUDA installed, or an Apple Silicon Mac (uses MPS acceleration automatically)

### Installation

#### Backend

1.  Navigate to the `backend` directory (or project root):
    ```bash
    cd backend
    ```
2.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```
    *Note: For GPU support, ensure you install the CUDA-enabled version of PyTorch.*

    On macOS (Apple Silicon), use this instead:
    ```bash
    pip install -r requirements-macos.txt
    ```
    *The `audio-separator[gpu]` entry in `requirements.txt` depends on onnxruntime-gpu, which has no macOS wheels and makes the install fail. The macOS variant enables MPS (Apple GPU) and CoreML acceleration automatically. Requires a native arm64 Python 3.10+ (PyTorch no longer ships Intel Mac wheels).*

#### Frontend

1.  Navigate to the `frontend` directory:
    ```bash
    cd frontend
    ```
2.  Install dependencies:
    ```bash
    npm install
    ```

### Usage

1.  Start the Backend:
    ```bash
    # From project root
    python -m uvicorn backend.main:app --reload
    ```
2.  Start the Frontend:
    ```bash
    # From frontend directory
    npm run dev
    ```
3.  Open your browser at `http://localhost:5173`.

### Model Management

Models are automatically downloaded to `backend/models` upon first use.

## License

MIT
