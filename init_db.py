import os

from src.infrastructure.database.client import get_dynamo_resource


def init_database() -> None:
    """Inicializa la tabla de DynamoDB con fondos de ejemplo."""
    dynamo = get_dynamo_resource()

    stage = os.getenv("STAGE", "local")
    table_name = "btg-pactual-funds-prod-table" if stage == "prod" else "BTGFundsTable"

    try:
        print(f"Conectando a tabla: {table_name} (Stage: {stage})...")
        table = dynamo.Table(table_name)
        _ = table.table_status
    except dynamo.meta.client.exceptions.ResourceNotFoundException:
        print(f"Error: la tabla {table_name} no existe en DynamoDB. Revisa el nombre.")
        return

    print("Cargando fondos iniciales...")
    funds = [
        {
            "id": "1",
            "name": "FPV_BTG_PACTUAL_RECAUDADORA",
            "min_amount": 75000,
            "category": "FPV",
        },
        {
            "id": "2",
            "name": "FPV_BTG_PACTUAL_ECOPETROL",
            "min_amount": 125000,
            "category": "FPV",
        },
        {
            "id": "3",
            "name": "DEUDAPRIVADA",
            "min_amount": 50000,
            "category": "FIC",
        },
        {
            "id": "4",
            "name": "FDO-ACCIONES",
            "min_amount": 250000,
            "category": "FIC",
        },
        {
            "id": "5",
            "name": "FPV_BTG_PACTUAL_DINAMICA",
            "min_amount": 100000,
            "category": "FPV",
        },
    ]

    with table.batch_writer() as batch:
        for fund in funds:
            batch.put_item(
                Item={
                    "PK": f'FUND#{fund["id"]}',
                    "SK": "METADATA",
                    "id": fund["id"],
                    "name": fund["name"],
                    "min_amount": fund["min_amount"],
                    "category": fund["category"],
                }
            )

    print(f"Fondos cargados correctamente en {table_name}.")


if __name__ == "__main__":
    init_database()