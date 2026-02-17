from decimal import Decimal

import boto3
from boto3.dynamodb.conditions import Key
from src.infrastructure.database.client import get_dynamo_resource
from src.application.ports import FundRepository
from src.domain.entities import Client, Fund, Transaction


def _float_to_decimal(obj):
    """Convierte floats a Decimal para que DynamoDB acepte los ítems."""
    if isinstance(obj, float):
        return Decimal(str(obj))
    if isinstance(obj, dict):
        return {k: _float_to_decimal(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_float_to_decimal(v) for v in obj]
    return obj

class DynamoFundRepository(FundRepository):
    def __init__(self, table_name: str):
        # Usamos el recurso centralizado para asegurar compatibilidad con Docker/AWS
        self.dynamo = get_dynamo_resource()
        self.table = self.dynamo.Table(table_name)

    def get_client(self, client_id: str) -> Client:
        """Obtiene un cliente o retorna uno nuevo con saldo inicial."""
        response = self.table.get_item(
            Key={'PK': f'CLIENT#{client_id}', 'SK': 'METADATA'}
        )
        if 'Item' not in response:
            return Client(
                id=client_id,
                name="Usuario Prueba",
                balance=500000.0,
                email="usuario@prueba.com",
                phone="+570000000000",
            )
        item = response["Item"]
        # DynamoDB devuelve Decimal para números; convertimos a float
        if "balance" in item:
            item = {**item, "balance": float(item["balance"])}
        return Client(**item)

    def get_fund(self, fund_id: str) -> Fund:
        """Busca la configuración de un fondo específico."""
        response = self.table.get_item(
            Key={'PK': f'FUND#{fund_id}', 'SK': 'METADATA'}
        )
        if 'Item' not in response:
            raise Exception(f"Fondo {fund_id} no encontrado")
        
        return Fund(**response['Item'])

    def save_transaction(self, transaction: Transaction, client: Client):
        """Guarda la transacción y actualiza el saldo del cliente de forma atómica."""
        with self.table.batch_writer() as batch:
            # 1. Actualizar estado del cliente (DynamoDB exige Decimal, no float)
            client_item = _float_to_decimal({
                'PK': f'CLIENT#{client.id}',
                'SK': 'METADATA',
                **client.model_dump(),
            })
            batch.put_item(Item=client_item)
            # 2. Registrar la nueva transacción (mode='json' para UUID/datetime serializables)
            tx_item = _float_to_decimal({
                'PK': f'CLIENT#{client.id}',
                'SK': f'TRANS#{transaction.id}',
                **transaction.model_dump(mode="json"),
            })
            batch.put_item(Item=tx_item)

    def get_transactions(self, client_id: str) -> list[Transaction]:
        """Consulta todas las transacciones vinculadas a un cliente."""
        # Buscamos en la partición del cliente (PK) 
        # y filtramos las Sort Keys (SK) que comiencen por TRANS#
        response = self.table.query(
            KeyConditionExpression=Key('PK').eq(f'CLIENT#{client_id}') & 
                                 Key('SK').begins_with('TRANS#')
        )
        
        items = response.get('Items', [])
        # Normalizar tipos DynamoDB (Decimal -> float) y construir entidades
        transactions = []
        for item in items:
            item = dict(item)
            if "amount" in item:
                item["amount"] = float(item["amount"])
            transactions.append(Transaction(**item))
        # Más recientes primero
        transactions.sort(key=lambda t: t.timestamp, reverse=True)
        return transactions