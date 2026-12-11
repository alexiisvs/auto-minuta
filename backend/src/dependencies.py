from fastapi import WebSocket, WebSocketException, status

from src.config import settings


async def valid_websocket_origin(websocket: WebSocket) -> None:
    """CORS no protege los WebSockets: sin esta verificación, cualquier página abierta en el
    navegador podría conectarse al backend local y leer las transcripciones en vivo."""
    origin = websocket.headers.get("origin")
    if origin not in settings.CORS_ORIGINS:
        raise WebSocketException(code=status.WS_1008_POLICY_VIOLATION)
