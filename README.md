# BTG Pactual Funds API

API para la gestión de fondos de inversión (suscripción, cancelación, historial y notificaciones). Incluye Auth JWT por roles, manejador global de excepciones, pruebas unitarias y despliegue con Serverless Framework.

## Requisitos

- Python 3.11+
- Docker (para DynamoDB local)
- Node.js (para Serverless Framework, solo si despliegas en AWS)

## Desarrollo local

1. **Variables de entorno** (`.env` en la raíz):

   ```env
   STAGE=local
   AWS_REGION=us-east-1
   JWT_SECRET=tu-secreto-local
   ```

2. **DynamoDB local**:

   ```bash
   docker-compose up -d
   python init_db.py
   ```

3. **API**:

   ```bash
   uvicorn src.main:app --reload
   ```

   Base URL: `http://localhost:8000`. Documentación: `http://localhost:8000/docs`.

## Autenticación (JWT) y roles

- **Login** (obtener token):

  ```http
  POST /auth/login?client_id=user1&scope=client
  ```

  Respuesta: `{ "access_token": "...", "token_type": "bearer" }`.

- **Uso en requests**: Header `Authorization: Bearer <access_token>`.

- **Roles (scope)**:
  - `client`: solo puede operar sobre su propio `client_id` (el `sub` del token).
  - `admin`: puede operar sobre cualquier `client_id`.

Los endpoints de fondos y transacciones requieren token con scope `admin` o `client`; si el scope es `client`, el `client_id` de la URL/query debe coincidir con el `sub` del token.

## Manejador global de excepciones

Cualquier error (dominio, validación, HTTP o no controlado) devuelve un JSON unificado:

```json
{
  "success": false,
  "error": {
    "code": "DOMAIN_ERROR",
    "message": "No tiene saldo disponible para vincularse al fondo FPV_..."
  }
}
```

Códigos posibles: `DOMAIN_ERROR`, `HTTP_ERROR`, `VALIDATION_ERROR`, `INTERNAL_ERROR`. Así se evita el "Internal Server Error" en HTML y se mantiene una API consistente.

## Pruebas unitarias (Pytest)

Desde la raíz del proyecto:

```bash
poetry install
poetry run pytest tests/ -v
```

O con `python -m pytest` si el entorno tiene `pytest` y el `src` en el path:

```bash
python -m pytest tests/ -v
```

Las pruebas cubren la lógica de `FundService`: suscripción (saldo suficiente/insuficiente), cancelación (con y sin suscripción previa) e historial, usando mocks del repositorio.

## Despliegue con Serverless Framework (CloudFormation)

Permite desplegar Lambda + API Gateway + DynamoDB con un solo comando.

1. **Instalar dependencias**:

   ```bash
   npm install
   poetry export -f requirements.txt -o requirements.txt
   ```

   (O usar `poetry run pip install -r requirements.txt` dentro del entorno que empaqueta Serverless.)

2. **Configurar AWS** (credenciales y región):

   ```bash
   export AWS_PROFILE=tu-perfil
   export AWS_REGION=us-east-1
   export JWT_SECRET=secreto-seguro-produccion
   ```

3. **Desplegar (CloudFormation generado por Serverless)**:

   ```bash
   npx serverless deploy --stage dev
   ```

   Bajo el capó, Serverless genera una plantilla de **AWS CloudFormation** que define toda la infraestructura (Lambda, API Gateway y la tabla DynamoDB). La URL base del API se muestra en la salida.

4. **Cargar fondos iniciales**: tras el primer despliegue, ejecutar la lógica de `init_db.py` contra la tabla creada por Serverless (nombre en el output o en `serverless.yml` como `TABLE_NAME`), o exponer un endpoint admin que ejecute esa carga.

La tabla usada por Lambda se define en `serverless.yml` como recurso `AWS::DynamoDB::Table` y se inyecta vía variable de entorno `TABLE_NAME`.

## Despliegue alternativo con Terraform

Además de Serverless/CloudFormation, el backend puede desplegarse con **Terraform**, manteniendo la infraestructura como código:

1. **Preparar el paquete de la Lambda** (ZIP compatible con AWS Lambda que incluya código y dependencias):

   Por ejemplo:

   ```bash
   poetry export -f requirements.txt -o requirements.txt
   mkdir -p build
   pip install -r requirements.txt -t build/
   cp -r src handler.py build/
   cd build
   zip -r ../btg-pactual-funds.zip .
   cd ..
   ```

2. **Inicializar y aplicar Terraform** (directorio `infra/terraform`):

   ```bash
   cd infra/terraform
   terraform init
   terraform apply \
     -var="stage=dev" \
     -var="aws_region=us-east-1" \
     -var="lambda_package=../btg-pactual-funds.zip" \
     -var="jwt_secret=secreto-seguro-produccion"
   ```

   Terraform creará:

   - Una tabla **DynamoDB** con partición `PK` y sort key `SK` (cifrada en reposo con KMS).
   - Una función **Lambda** con variables de entorno `STAGE`, `TABLE_NAME` y `JWT_SECRET`.
   - Un API HTTP en **API Gateway v2** (rutas `ANY /` y `ANY /{proxy+}`).
   - Un rol **IAM** con permisos mínimos `GetItem`, `PutItem` y `Query` sobre la tabla DynamoDB (y sus índices), más permisos de logs en CloudWatch.

   La salida de `terraform apply` mostrará la URL base del API (`http_api_url`) y el nombre de la tabla DynamoDB.

## Cifrado en reposo (DynamoDB + KMS)

En `serverless.yml` la tabla DynamoDB tiene habilitado **cifrado en reposo** con AWS KMS:

```yaml
SSESpecification:
  SSEEnabled: true
  SSEType: KMS
```

- Los datos sensibles en DynamoDB (por ejemplo datos de cliente) quedan cifrados en disco.
- Por defecto se usa la clave administrada por AWS para DynamoDB. Opcionalmente puedes indicar una clave KMS propia con `KMSMasterKeyId: alias/tu-alias` para mayor control y auditoría.

Para datos sensibles adicionales (ej. campos concretos), se puede combinar con cifrado a nivel de aplicación antes de escribir en DynamoDB, usando la misma clave KMS o una dedicada.

## Estructura del proyecto

```
src/
  api/           # Auth JWT, manejo global de excepciones
  application/   # FundService, puertos
  domain/        # Entidades, excepciones
  infrastructure/ # DynamoDB, notificaciones
handler.py       # Entrada Lambda (Mangum)
serverless.yml   # Definición Serverless (Lambda, API Gateway, DynamoDB)
tests/           # Pytest (FundService)
```

## Endpoints

| Método | Ruta | Auth | Descripción |
|--------|------|------|-------------|
| POST | `/auth/login` | No | Obtiene JWT (`client_id`, `scope`) |
| POST | `/funds/subscribe` | Sí (admin/client) | Suscripción a fondo |
| POST | `/funds/unsubscribe` | Sí | Cancelación de suscripción |
| GET | `/transactions/{client_id}` | Sí | Historial de transacciones |
