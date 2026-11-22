from fastapi import APIRouter, HTTPException, status, Request, Depends
from sqlalchemy import select
from app.models.models import Payment, PaymentStatus, User
from app.api.auth import get_current_user
from sqlalchemy.ext.asyncio import AsyncSession
from app.schemas.schemas import Transaction, TransactionResponse
from sqlalchemy.exc import IntegrityError
from app.core.db import get_db

router = APIRouter()

@router.post("/transaction",
    response_model=TransactionResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Создание транзакции"
)
async def transaction_create(
        transaction: Transaction,
        get_user: User = Depends(get_current_user),
        db: AsyncSession = Depends(get_db),
        ):
    payment = Payment(
        user_id=get_user.id,
        amount = transaction.amount,
        currency = transaction.currency,
        idempotency_key = transaction.idempotency_key,
        description = transaction.description
    )
   
    db.add(payment)
    try:
        await db.commit()
        await db.refresh(payment)
        return payment
    except IntegrityError:
        # на колонке стоит unique constraint — дубликат не вставился
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This idempotency key is already used",
        )

@router.get("/User_all_transaction",
    response_model=list[TransactionResponse],
    status_code=status.HTTP_200_OK,
    summary="Все транзакции пользователя"
)
async def user_all_transaction(
    get_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    ):
    stmt = select(Payment).where(Payment.user_id == get_user.id)
    result = await db.execute(stmt)
    transactions = result.scalars().all()
    return transactions