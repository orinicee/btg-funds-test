from fastapi import FastAPI, HTTPException, Depends, Query
from src.application.fund_service import FundService
from src.infrastructure.database.dynamo_repository import DynamoFundRepository
from src.domain.exceptions import DomainException

app = FastAPI(
    title="BTG Pactual Funds API", 
    description="API para la gestión de fondos de inversión - Prueba Técnica",
    version="1.0.0"
)

# Dependencia: Aquí inyectamos el repositorio real
def get_service():
    # Asegúrate de que el nombre de la tabla coincida con el de init_db.py
    repo = DynamoFundRepository("BTGFundsTable")
    return FundService(repository=repo)

@app.post("/funds/subscribe", tags=["Transacciones"])
async def subscribe(
    client_id: str, 
    fund_id: str, 
    notify: str = Query(..., regex="^(email|sms)$"), # Validamos que solo sea email o sms
    service: FundService = Depends(get_service)
):
    try:
        transaction = service.subscribe(client_id, fund_id, notify)
        return {
            "status": "success", 
            "message": f"Suscripción exitosa al fondo {fund_id}",
            "transaction_id": str(transaction.id)
        }
    except DomainException as e:
        raise HTTPException(status_code=400, detail=getattr(e, "message", str(e)))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error interno: {str(e)}")

@app.post("/funds/unsubscribe", tags=["Transacciones"])
async def unsubscribe(
    client_id: str, 
    fund_id: str, 
    service: FundService = Depends(get_service)
):
    try:
        transaction = service.unsubscribe(client_id, fund_id)
        return {
            "status": "success", 
            "message": "Cancelación exitosa",
            "refunded_amount": transaction.amount,
            "transaction_id": str(transaction.id)
        }
    except DomainException as e:
        raise HTTPException(status_code=400, detail=getattr(e, "message", str(e)))
    except Exception as e:
        raise HTTPException(status_code=500, detail="No se pudo procesar la cancelación")

@app.get("/transactions/{client_id}", tags=["Consultas"])
async def history(client_id: str, service: FundService = Depends(get_service)):
    """
    Punto 3 de la prueba: Ver historial de transacciones (aperturas y cancelaciones).
    """
    try:
        transactions = service.get_history(client_id)
        return {
            "client_id": client_id,
            "total_transactions": len(transactions),
            "history": transactions
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail="Error al consultar el historial")