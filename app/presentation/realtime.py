"""Endpoint WebSocket."""
from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.business_logic.statistik import rekap_laporan

router = APIRouter()


@router.websocket("/ws")
async def ws_endpoint(websocket: WebSocket):
    c = websocket.app.state.container
    await c.hub.sambung(websocket)
    try:
        await websocket.send_json({"type": "statistik", "data": rekap_laporan(c.service.daftar())})
        while True:
            await websocket.receive_text()  # menunggu sampai klien menutup koneksi
    except WebSocketDisconnect:
        pass
    finally:
        await c.hub.putus(websocket)
