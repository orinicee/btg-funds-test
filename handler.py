"""
Punto de entrada para AWS Lambda.
Mangum adapta ASGI (FastAPI) al formato de eventos de Lambda + API Gateway.
"""
from mangum import Mangum
from src.main import app

handler = Mangum(app, lifespan="off")
