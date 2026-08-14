import os
import torch
from fastapi import FastAPI, UploadFile, File, WebSocket, WebSocketDisconnect, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
import shutil
import uuid
import logging
from .separator_service import SeparatorService

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("main")

app = FastAPI()

# Directories
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMP_DIR = os.path.join(BASE_DIR, "temp_uploads")
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")
MODELS_DIR = os.path.join(BASE_DIR, "backend", "models")
os.makedirs(TEMP_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(MODELS_DIR, exist_ok=True)

print(f"Mounting static files from: {OUTPUT_DIR}")
print(f"Models directory: {MODELS_DIR}")

# Mount static files for playback
app.mount("/outputs", StaticFiles(directory=OUTPUT_DIR), name="outputs")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Services
separator_service = SeparatorService()

# WebSocket Manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            await connection.send_json(message)

manager = ConnectionManager()

@app.websocket("/ws/progress")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)

async def log_callback(message: str):
    await manager.broadcast({"type": "log", "data": message})

@app.on_event("startup")
async def startup_event():
    # Initialize separator with our log callback
    separator_service.initialize_separator(log_callback=log_callback, model_file_dir=MODELS_DIR)

@app.get("/system-status")
async def get_system_status():
    """Check system capabilities (CUDA / Apple MPS GPU availability)"""
    cuda_available = torch.cuda.is_available()
    mps_available = torch.backends.mps.is_available()
    if cuda_available:
        device_name = torch.cuda.get_device_name(0)
    elif mps_available:
        device_name = "Apple Silicon (MPS)"
    else:
        device_name = "CPU"
    return {
        "cuda_available": cuda_available,
        "mps_available": mps_available,
        "gpu_available": cuda_available or mps_available,
        "device_name": device_name,
        "torch_version": torch.__version__
    }

@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    file_id = str(uuid.uuid4())
    file_ext = os.path.splitext(file.filename)[1]
    file_path = os.path.join(TEMP_DIR, f"{file_id}{file_ext}")
    
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    return {"file_path": file_path, "file_id": file_id}

@app.post("/separate")
async def separate_audio(data: dict, background_tasks: BackgroundTasks):
    input_path = data.get("file_path")
    model_name = data.get("model", "htdemucs_6s")
    output_format = data.get("output_format", "mp3")
    
    if not input_path or not os.path.exists(input_path):
        return JSONResponse(status_code=400, content={"message": "File not found"})

    # Create output directory for this separation
    separation_id = str(uuid.uuid4())
    output_path = os.path.join(OUTPUT_DIR, separation_id)
    
    background_tasks.add_task(run_separation_task, input_path, output_path, model_name, output_format)
    
    return {"message": "Separation started", "separation_id": separation_id}

async def run_separation_task(input_path: str, output_path: str, model_name: str, output_format: str):
    try:
        output_files = await separator_service.separate_audio(input_path, output_path, model_name, output_format)
        
        # Format results for frontend
        results = []
        for file_path in output_files:
            filename = os.path.basename(file_path)
            # URL should be relative to where static files are mounted
            # We mounted /outputs to OUTPUT_DIR
            # File is in OUTPUT_DIR/separation_id/filename
            separation_id = os.path.basename(os.path.dirname(file_path))
            url = f"/outputs/{separation_id}/{filename}"
            results.append({"filename": filename, "url": url})
            
        await manager.broadcast({"type": "complete", "results": results})
        
    except Exception as e:
        logger.error(f"Separation failed: {e}")
        await manager.broadcast({"type": "error", "message": str(e)})
