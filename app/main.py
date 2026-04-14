from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from .models import JarvisRequest, JarvisResponse
from .jarvis_engine import JarvisEngine
from .websocket_manager import manager
import json
import os

# Load environment variables
load_dotenv()

app = FastAPI(title="JARVIS AI Assistant", version="1.0.0")

# CORS for Angular
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

jarvis = JarvisEngine()

@app.get("/")
async def root():
    return {"message": "JARVIS AI Assistant API"}

@app.post("/command", response_model=JarvisResponse)
async def process_command(request: JarvisRequest):
    result = await jarvis.process_command(request.command)
    return JarvisResponse(**result)

@app.websocket("/ws/{client_id}")
async def websocket_endpoint(websocket: WebSocket, client_id: str):
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            result = await jarvis.process_command(data)
            await manager.send_message(json.dumps(result), websocket)
    except WebSocketDisconnect:
        manager.disconnect(websocket)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)