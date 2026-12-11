from typing import Annotated

from fastapi import Depends, Request

from src.whisper.client import Transcriber


async def get_transcriber(request: Request) -> Transcriber:
    """El modelo se carga una sola vez en el lifespan y se comparte en toda la app."""
    return request.app.state.transcriber


TranscriberDep = Annotated[Transcriber, Depends(get_transcriber)]
