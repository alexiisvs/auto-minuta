from typing import Annotated

from fastapi import Depends

from src.auth.constants import LOCAL_USER_ID, LOCAL_USER_NAME
from src.auth.schemas import User

_LOCAL_USER = User(id=LOCAL_USER_ID, name=LOCAL_USER_NAME)


async def get_current_user() -> User:
    """Usuario que hace la petición.

    Mientras no haya login, siempre es el usuario local. Cuando se implemente la autenticación,
    solo cambia esta función (validar el JWT de la cookie) y todas las rutas quedan protegidas.
    """
    return _LOCAL_USER


CurrentUser = Annotated[User, Depends(get_current_user)]
