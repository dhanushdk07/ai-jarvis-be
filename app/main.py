from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from app.lyra_engine import LyraEngine
from .models import LyraRequest, LyraResponse

from .websocket_manager import manager
import json
import os

# Load environment variables
load_dotenv()

app = FastAPI(title="LYRA AI Assistant", version="1.0.0")

# CORS for Angular
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

lyra = LyraEngine()

@app.get("/")
async def root():
    return {"message": "LYRA AI Assistant API"}

@app.post("/command", response_model=LyraResponse)
async def process_command(request: LyraRequest):
    result = await lyra.process_command(request.command)
    return LyraResponse(**result)

@app.websocket("/ws/{client_id}")
async def websocket_endpoint(websocket: WebSocket, client_id: str):
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            result = await lyra.process_command(data)
            await manager.send_message(json.dumps(result), websocket)
    except WebSocketDisconnect:
        manager.disconnect(websocket)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)