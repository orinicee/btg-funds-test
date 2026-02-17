import os
from datetime import datetime, timedelta
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel

# Configuración (en producción usar env/Secrets Manager)
JWT_SECRET = os.getenv("JWT_SECRET", "change-me-in-production")
JWT_ALGORITHM = "HS256"
JWT_EXPIRE_MINUTES = int(os.getenv("JWT_EXPIRE_MINUTES", "60"))

security = HTTPBearer(auto_error=False)


class TokenPayload(BaseModel):
    sub: str          # user id / client_id
    scope: str        # "admin" | "client"
    exp: int          # Unix timestamp
    iat: int


def create_access_token(sub: str, scope: str) -> str:
    now = datetime.utcnow()
    payload = {
        "sub": sub,
        "scope": scope,
        "exp": now + timedelta(minutes=JWT_EXPIRE_MINUTES),
        "iat": now,
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)


def decode_token(token: str) -> TokenPayload:
    try:
        data = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        return TokenPayload(**data)
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token expirado",
        )
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido",
        )


async def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(security)]
) -> TokenPayload:
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Falta el token de autorización",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return decode_token(credentials.credentials)


def require_scope(*allowed_scopes: str):
    """Devuelve una dependencia que exige uno de los scopes indicados. Uso: Depends(require_scope('admin', 'client'))."""
    async def _check(
        payload: Annotated[TokenPayload, Depends(get_current_user)]
    ) -> TokenPayload:
        if payload.scope not in allowed_scopes:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Acceso denegado. Se requiere uno de los roles: {', '.join(allowed_scopes)}",
            )
        return payload
    return _check


# Tipos para inyectar en endpoints
CurrentUser = Annotated[TokenPayload, Depends(get_current_user)]
RequireAdmin = require_scope("admin")
RequireClient = require_scope("client")
RequireAdminOrClient = require_scope("admin", "client")
