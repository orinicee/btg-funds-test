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


@app.post("/funds/subscribe", tags=["Transacciones"])
async def subscribe(
    client_id: str,
    fund_id: str,
    notify: str = Query(..., pattern="^(email|sms)$"),
    service: FundService = Depends(get_service),
    current_user=Depends(require_scope("admin", "client")),
):
    _ensure_client_access(current_user, client_id)
    transaction = service.subscribe(client_id, fund_id, notify)
    return {
        "status": "success",
        "message": f"Suscripción exitosa al fondo {fund_id}",
        "transaction_id": str(transaction.id),
    }


@app.post("/funds/unsubscribe", tags=["Transacciones"])
async def unsubscribe(
    client_id: str,
    fund_id: str,
    service: FundService = Depends(get_service),
    current_user=Depends(require_scope("admin", "client")),
):
    _ensure_client_access(current_user, client_id)
    transaction = service.unsubscribe(client_id, fund_id)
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
