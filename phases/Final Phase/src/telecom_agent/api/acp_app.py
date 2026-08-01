"""WebSocket-facing ACP broker health and message demonstration service."""
from fastapi import FastAPI, WebSocket, WebSocketDisconnect

app = FastAPI(title="Telecom ACP Broker", version="1.0.0")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "protocol": "ACP/WebSocket"}


@app.websocket("/acp")
async def acp_socket(socket: WebSocket) -> None:
    await socket.accept()
    try:
        while True:
            message = await socket.receive_json()
            await socket.send_json({"accepted": True, "message": message})
    except WebSocketDisconnect:
        return
