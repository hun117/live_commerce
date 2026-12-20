from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles

app = FastAPI()

clients: list[WebSocket] = []


@app.websocket("/ws")
async def signaling(websocket: WebSocket):
    await websocket.accept()

    if len(clients) >= 2:
        await websocket.close(code=1008)
        return

    clients.append(websocket)

    try:
        while True:
            data = await websocket.receive_text()

            # 자신을 제외한 상대방에게 메시지 전달
            for client in clients.copy():
                if client != websocket:
                    await client.send_text(data)

    except WebSocketDisconnect:
        pass

    finally:
        if websocket in clients:
            clients.remove(websocket)


app.mount(
    "/",
    StaticFiles(directory="static", html=True),
    name="static"
)