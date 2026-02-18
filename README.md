# Prueba Técnica – Ingeniero de Desarrollo Back End

**BTG Pactual** · Fecha de entrega: Febrero 18 2026

Este repositorio contiene mi solución a la prueba técnica. La estructura del proyecto responde a las dos partes solicitadas:

- **Parte 1 – Fondos (80%):** API REST para gestión de fondos de inversión, desplegada en AWS.
- **Parte 2 – SQL (20%):** Scripts PostgreSQL para la base de datos BTG y consultas solicitadas.

### API desplegada en AWS

**URL base:** `https://7h3ipog6x9.execute-api.us-east-1.amazonaws.com`

Ejemplos:
- Login: `POST https://7h3ipog6x9.execute-api.us-east-1.amazonaws.com/auth/login?client_id=user1&scope=client`
- Docs (Swagger): `https://7h3ipog6x9.execute-api.us-east-1.amazonaws.com/docs`

---

## Contenido del repositorio

```
btg-funds-test/
├── src/                    # Código fuente Parte 1 (API fondos)
├── tests/                  # Pruebas unitarias
├── postman/                # Colección Postman
├── sql/                    # Parte 2: Scripts y consultas SQL
├── handler.py              # Entrada Lambda
├── serverless.yml          # Infraestructura (CloudFormation)
├── init_db.py              # Carga inicial de fondos
└── requirements.txt
```

---

# Parte 1 – Fondos (80%)

## 1. Tecnologías utilizadas

Elegí **Python con FastAPI** por su rendimiento asíncrono, validación automática con Pydantic y documentación OpenAPI integrada. El stack incluye:

- **Lenguaje:** Python 3.11+
- **Framework:** FastAPI
- **Base de datos NoSQL:** Amazon DynamoDB
- **Infraestructura:** Serverless Framework (Lambda + API Gateway)
- **Autenticación:** JWT con scopes (admin/client)
- **Adaptador:** Mangum (ASGI para Lambda)

---

## 2. Modelo de datos NoSQL

Diseñé un modelo de **Single Table Design** en DynamoDB que soporta todas las operaciones requeridas en una sola tabla:

| PK                | SK          | Descripción                                      |
|-------------------|-------------|--------------------------------------------------|
| `CLIENT#{client_id}` | `METADATA`  | Datos del cliente (nombre, saldo, email, teléfono, suscripciones) |
| `FUND#{fund_id}`    | `METADATA`  | Configuración del fondo (nombre, monto mínimo, categoría)        |
| `CLIENT#{client_id}` | `TRANS#{uuid}` | Registro de transacción (apertura o cancelación)         |

Ventajas de este diseño:
- Consultas por cliente (historial y estado) en una sola partición.
- Escalado sin necesidad de joins.
- Un solo recurso que gestionar en IAM.

---

## 3. API REST – Funcionalidades implementadas

| Funcionalidad                         | Endpoint                    | Método |
|--------------------------------------|-----------------------------|--------|
| Suscribirse a un fondo (apertura)    | `/funds/subscribe`          | POST   |
| Cancelar suscripción                 | `/funds/unsubscribe`        | POST   |
| Ver historial de transacciones       | `/transactions/{client_id}` | GET    |
| Notificación (email/SMS) al suscribirse | Integrado en subscribe   | -      |
| Login (obtener JWT)                  | `/auth/login`               | POST   |

Documentación interactiva en `/docs` (Swagger UI).

---

## 4. Requerimientos de calidad

### Manejo de excepciones

Implementé un manejador global que devuelve respuestas JSON unificadas:

```json
{
  "success": false,
  "error": {
    "code": "DOMAIN_ERROR",
    "message": "No tiene saldo disponible para vincularse al fondo FPV_BTG_PACTUAL_RECAUDADORA"
  }
}
```

Códigos: `DOMAIN_ERROR`, `HTTP_ERROR`, `VALIDATION_ERROR`, `INTERNAL_ERROR`.

### Código limpio (Clean Code)

- **Separación por capas:** `api`, `application`, `domain`, `infrastructure`
- **Puertos y adaptadores:** `FundRepository` y `NotificationProvider` como interfaces
- **Tipado estático** en servicios, entidades y dependencias
- **Defaults inmutables:** uso de `Field(default_factory=list)` para listas en Pydantic
- **Funciones y clases pequeñas** con responsabilidad única

### Pruebas unitarias

Ejecución: `pytest tests/ -v`

Las pruebas cubren:
- Suscripción exitosa (descuento de saldo, registro de transacción)
- Suscripción con saldo insuficiente (`InsufficientBalanceException`)
- Cancelación exitosa (reintegro, eliminación de suscripción)
- Cancelación sin suscripción previa (`NotSubscribedException`)
- Historial delegado al repositorio

### Buenas prácticas de seguridad y mantenibilidad

- **JWT** con expiración configurable y `JWT_SECRET` desde variables de entorno
- **Autorización por roles** con `require_scope` centralizado
- **IAM de menor privilegio** para Lambda (solo `GetItem`, `PutItem`, `BatchWriteItem`, `Query`)
- **Cifrado en reposo** de DynamoDB con AWS KMS

---

## 5. Autenticación, autorización, perfilamiento y encriptación

| Aspecto             | Implementación                                                                 |
|---------------------|-------------------------------------------------------------------------------|
| **Autenticación**   | JWT (HS256), obtenido con `POST /auth/login?client_id=X&scope=admin|client`    |
| **Autorización**    | Header `Authorization: Bearer <token>` en todos los endpoints protegidos      |
| **Perfilamiento**   | Scopes `admin` y `client`: admin opera sobre cualquier cliente; client solo sobre su propio `client_id` (sub del token) |
| **Encriptación**    | Cifrado en reposo en DynamoDB con KMS; secreto JWT vía variable de entorno    |

---

## 6. Despliegue

### Con Serverless Framework (CloudFormation)

```bash
npm install
npx serverless deploy --stage dev
```

La plantilla define Lambda, API Gateway HTTP API y tabla DynamoDB. La URL se muestra en la salida.

### Con Terraform

Documentado en `README.md` (sección “Despliegue alternativo con Terraform”) con comandos para inicializar y aplicar usando el paquete Lambda generado.

---

## 7. Infraestructura en AWS

Todos los recursos están desplegados en AWS:

- **Lambda** para la API
- **API Gateway HTTP API** como puerta de entrada
- **DynamoDB** para persistencia
- **IAM** con permisos mínimos
- **CloudWatch** para logs

---

## 8. Justificación de arquitectura y diagrama

Opté por una **arquitectura hexagonal (Ports & Adapters)** con capas claras:

- **API:** Entrada HTTP, auth, manejo de excepciones
- **Aplicación:** `FundService` como caso de uso central
- **Dominio:** Entidades (`Fund`, `Client`, `Transaction`) y excepciones de negocio
- **Infraestructura:** DynamoDB (repositorio) y providers de notificación (Factory)

Esto permite:
- Probar la lógica de negocio sin base de datos real
- Cambiar DynamoDB o notificaciones sin afectar el dominio
- Mantener dependencias apuntando hacia el dominio

### Diagrama de arquitectura

```
┌─────────────────────────────────────────────────────────────────┐
│                         Cliente (Postman / App)                  │
└────────────────────────────────┬────────────────────────────────┘
                                 │ HTTPS
                                 ▼
┌─────────────────────────────────────────────────────────────────┐
│                      AWS API Gateway (HTTP API)                  │
└────────────────────────────────┬────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────┐
│              AWS Lambda ── FastAPI + Mangum                      │
│  ┌─────────┐  ┌─────────────┐  ┌──────────┐  ┌───────────────┐  │
│  │   API   │→ │ FundService │→ │ Domain   │  │ Ports (inter.)│  │
│  │ (auth)  │  │ (caso uso)  │  │ (ent.)   │  │               │  │
│  └─────────┘  └──────┬──────┘  └──────────┘  └───────┬───────┘  │
│                      │                                │          │
│                      ▼                                ▼          │
│              ┌───────────────┐              ┌─────────────────┐  │
│              │ DynamoDB Repo │              │ Notif. Providers│  │
│              └───────┬───────┘              └─────────────────┘  │
└──────────────────────┼──────────────────────────────────────────┘
                       │
                       ▼
              ┌─────────────────┐
              │    DynamoDB     │  (cifrado en reposo KMS)
              └─────────────────┘
```

---

## 9. Colección Postman

La colección está en **`postman/BTG-Pactual-Funds-API.postman_collection.json`**.

**Uso:**
1. Importar en Postman
2. Configurar `baseUrl`:
   - **AWS (desplegado):** `https://7h3ipog6x9.execute-api.us-east-1.amazonaws.com`
   - **Local:** `http://localhost:8000`
3. Ejecutar **Login (client)** o **Login (admin)**; el token se guarda en `{{access_token}}`
4. Los demás requests usan automáticamente ese token

---

## Configuración local (Parte 1)

1. Variables de entorno (`.env`):

   ```env
   STAGE=local
   AWS_REGION=us-east-1
   JWT_SECRET=tu-secreto-local
   ```

2. DynamoDB local (Docker):

   ```bash
   docker-compose up -d
   python init_db.py
   ```

3. Ejecutar la API:

   ```bash
   uvicorn src.main:app --reload
   ```

   URL base: `http://localhost:8000`. Docs: `http://localhost:8000/docs`.

---

# Parte 2 – SQL (20%)

La solución SQL corresponde a la base de datos **BTG** (PostgreSQL) descrita en la prueba.

## Ubicación de la solución

Los scripts y consultas están en la carpeta **`sql/`** de este proyecto:

- `01_crear_base.sql` – Creación de base de datos, schema, tablas, constantes y relaciones (FK)
- `02_consultas.sql` – Consulta: *Obtener los nombres de los clientes que tienen inscrito algún producto disponible solo en las sucursales que visitan*

## Estructura de `sql/`

```
sql/
├── README.md           # Descripción de la Parte 2
├── 01_crear_base.sql   # Scripts DDL (PostgreSQL)
└── 02_consultas.sql    # Consultas solicitadas
```

La implementación cumple con los requerimientos: schema `btg_pactual`, tablas `Cliente`, `Sucursal`, `Producto`, `Inscripcion`, `Disponibilidad` y `Visitan` con PKs y FKs. La consulta obtiene clientes cuyo producto inscrito está disponible únicamente en sucursales que visitan (no existe ninguna sucursal con ese producto que el cliente no visite).

---

## Información de fondos (referencia)

| ID | Nombre                     | Monto mínimo | Categoría |
|----|----------------------------|--------------|-----------|
| 1  | FPV_BTG_PACTUAL_RECAUDADORA| COP $75.000  | FPV       |
| 2  | FPV_BTG_PACTUAL_ECOPETROL  | COP $125.000 | FPV       |
| 3  | DEUDAPRIVADA               | COP $50.000  | FIC       |
| 4  | FDO-ACCIONES               | COP $250.000 | FIC       |
| 5  | FPV_BTG_PACTUAL_DINAMICA   | COP $100.000 | FPV       |

---

## Endpoints de la API (Parte 1)

| Método | Ruta                   | Auth     | Descripción                    |
|--------|------------------------|----------|--------------------------------|
| POST   | `/auth/login`          | No       | Obtener JWT                     |
| POST   | `/funds/subscribe`     | Sí       | Suscribirse a un fondo          |
| POST   | `/funds/unsubscribe`   | Sí       | Cancelar suscripción            |
| GET    | `/transactions/{client_id}` | Sí | Historial de transacciones |
