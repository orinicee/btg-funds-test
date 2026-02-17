import time
from src.infrastructure.database.client import get_dynamo_resource

def init_database():
    dynamo = get_dynamo_resource()
    table_name = 'BTGFundsTable'

    # 1. Crear la Tabla
    try:
        print(f"Creando tabla {table_name}...")
        table = dynamo.create_table(
            TableName=table_name,
            KeySchema=[
                {'AttributeName': 'PK', 'KeyType': 'HASH'},  # Partition Key
                {'AttributeName': 'SK', 'KeyType': 'RANGE'}  # Sort Key
            ],
            AttributeDefinitions=[
                {'AttributeName': 'PK', 'AttributeType': 'S'},
                {'AttributeName': 'SK', 'AttributeType': 'S'}
            ],
            ProvisionedThroughput={
                'ReadCapacityUnits': 5,
                'WriteCapacityUnits': 5
            }
        )
        # Esperar a que la tabla se cree (especialmente en AWS real)
        table.meta.client.get_waiter('table_exists').wait(TableName=table_name)
        print("✅ Tabla creada exitosamente.")
    except dynamo.meta.client.exceptions.ResourceInUseException:
        print("⚠️ La tabla ya existe. Procediendo a cargar datos...")
        table = dynamo.Table(table_name)

    # 2. Cargar los Fondos Iniciales (Requisito de la prueba)
    print("Cargando fondos iniciales...")
    funds = [
        {"id": "1", "name": "FPV_BTG_PACTUAL_RECAUDADORA", "min_amount": 75000, "category": "FPV"},
        {"id": "2", "name": "FPV_BTG_PACTUAL_ECOPETROL", "min_amount": 125000, "category": "FPV"},
        {"id": "3", "name": "DEUDAPRIVADA", "min_amount": 50000, "category": "FIC"},
        {"id": "4", "name": "FDO-ACCIONES", "min_amount": 250000, "category": "FIC"},
        {"id": "5", "name": "FPV_BTG_PACTUAL_DINAMICA", "min_amount": 100000, "category": "FPV"},
    ]

    with table.batch_writer() as batch:
        for fund in funds:
            batch.put_item(Item={
                'PK': f'FUND#{fund["id"]}',
                'SK': 'METADATA',
                'id': fund["id"],
                'name': fund["name"],
                'min_amount': fund["min_amount"],
                'category': fund["category"]
            })
    
    print("✅ Fondos cargados correctamente.")

if __name__ == "__main__":
    init_database()