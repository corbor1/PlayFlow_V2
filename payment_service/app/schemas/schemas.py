from decimal import Decimal
from uuid import UUID
from app.models.models import PaymentStatus
from pydantic import BaseModel, EmailStr
from datetime import datetime

class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str

class UserCreateResponse(BaseModel):
    id: int
    username: str
    balance: Decimal
    email: str
    is_active: bool
    created_at: datetime

class UserResponse(BaseModel):
    id: int
    username: str
    balance: Decimal
    email: str
    is_active: bool
    created_at: datetime
    updated_at: datetime

# Модель для ответа токена
class Token(BaseModel):
    access_token: str
    token_type: str

class Transaction(BaseModel):
    to_user_id: int
    amount: Decimal 
    currency: str = "RUB"  
    idempotency_key: str
    description: str

class TransactionResponse(Transaction):
    id: UUID
    user_id: int
    status: PaymentStatus
    created_at: datetime
    updated_at: datetime

# class TransactionStatus (Transaction):
