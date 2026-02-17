from enum import Enum
from pydantic import BaseModel, Field, field_validator
from typing import Optional
from uuid import UUID, uuid4
from datetime import datetime

class TransactionType(str, Enum):
    SUBSCRIBE = "OPENING"
    CANCEL = "CANCELLATION"

class FundCategory(str, Enum):
    FPV = "FPV"
    FIC = "FIC"

class Fund(BaseModel):
    id: str 
    name: str 
    min_amount: float 
    category: FundCategory

class Transaction(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    fund_id: str
    fund_name: str
    amount: float
    type: TransactionType
    timestamp: datetime = Field(default_factory=datetime.now)

class Client(BaseModel):
    id: str
    name: str
    balance: float
    subscriptions: list[str] = [] # IDs de fondos activos
    email: str 
    phone: str