import boto3
import os
from dotenv import load_dotenv

load_dotenv()

def get_dynamo_resource():
    # Si estamos en local, usamos el endpoint de Docker
    if os.getenv("STAGE") == "local":
        return boto3.resource(
            'dynamodb',
            endpoint_url='http://localhost:8001',
            region_name=os.getenv("AWS_REGION", "us-east-1"),
            aws_access_key_id='local',
            aws_secret_access_key='local'
        )
    # Para producción/AWS Real
    return boto3.resource('dynamodb')