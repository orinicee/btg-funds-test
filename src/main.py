from typing import Optional

from fastapi import Depends, Query, HTTPException, status, FastAPI

from src.api.exception_handlers import register_exception_handlers
from src.api.auth import create_access_token, require_scope
from src.application.fund_service import FundService
from src.infrastructure.database.dynamo_repository import DynamoFundRepository

app = FastAPI(
    title="BTG Pactual Funds API",
    description="API para la gestión de fondos de inversión - Prueba Técnica",
    version="1.0.0",
)
register_exception_handlers(app)


def get_service():
    import os
    table_name = os.getenv("TABLE_NAME", "BTGFundsTable")
    repo = DynamoFundRepository(table_name)
    return FundService(repository=repo)


@app.post("/auth/login", tags=["Auth"])
async def login(
    client_id: str = Query(..., description="ID del cliente o usuario"),
    scope: str = Query(..., pattern="^(admin|client)$", description="Rol: admin o client"),
):
    """Obtiene un JWT para Authorization: Bearer <token>."""
    token = create_access_token(sub=client_id, scope=scope)
    return {"access_token": token, "token_type": "bearer"}


def _ensure_client_access(current_user, client_id: str):
    if current_user.scope == "client" and current_user.sub != client_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Solo puede consultar o operar sobre su propio perfil",
        )


def _resolve_client_id(
    client_id: Optional[str], current_user
) -> str:
    """Si es client, usa el sub del token si no se pasó client_id. Si es admin, exige client_id."""
    if client_id is not None:
        return client_id
    if current_user.scope == "client":
        return current_user.sub
    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="El rol admin debe indicar client_id en la petición",
    )


@app.post("/funds/subscribe", tags=["Transacciones"])
async def subscribe(
    fund_id: str = Query(..., description="ID del fondo"),
    notify: str = Query(..., pattern="^(email|sms)$", alias="notify_by", description="Canal: email o sms"),
    client_id: Optional[str] = Query(None, description="ID del cliente (opcional si eres client; obligatorio si eres admin)"),
    service: FundService = Depends(get_service),
    current_user=Depends(require_scope("admin", "client")),
):
    effective_client_id = _resolve_client_id(client_id, current_user)
    _ensure_client_access(current_user, effective_client_id)
    transaction = service.subscribe(effective_client_id, fund_id, notify)
    return {
        "status": "success",
        "message": f"Suscripción exitosa al fondo {fund_id}",
        "transaction_id": str(transaction.id),
    }


@app.post("/funds/unsubscribe", tags=["Transacciones"])
async def unsubscribe(
    fund_id: str = Query(..., description="ID del fondo"),
    client_id: Optional[str] = Query(None, description="ID del cliente (opcional si eres client; obligatorio si eres admin)"),
    service: FundService = Depends(get_service),
    current_user=Depends(require_scope("admin", "client")),
):
    effective_client_id = _resolve_client_id(client_id, current_user)
    _ensure_client_access(current_user, effective_client_id)
    transaction = service.unsubscribe(effective_client_id, fund_id)
    return {
        "status": "success",
        "message": "Cancelación exitosa",
        "refunded_amount": transaction.amount,
        "transaction_id": str(transaction.id),
    }


@app.get("/transactions/{client_id}", tags=["Consultas"])
async def history(
    client_id: str,
    service: FundService = Depends(get_service),
    current_user=Depends(require_scope("admin", "client")),
):
    _ensure_client_access(current_user, client_id)
    transactions = service.get_history(client_id)
    return {
        "client_id": client_id,
        "total_transactions": len(transactions),
        "history": [t.model_dump(mode="json") for t in transactions],
    }
