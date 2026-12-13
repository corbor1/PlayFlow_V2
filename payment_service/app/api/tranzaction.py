from fastapi import APIRouter, HTTPException, status, Request, Depends
from sqlalchemy import select
from app.models.models import Payment, PaymentStatus, User
from app.api.auth import get_current_user
from app.integrations.balnce_operation import buy_operation, refill_operation, get_transaction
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
        user_id = get_user.id,
        amount = transaction.amount,
        currency = transaction.currency,
        idempotency_key = transaction.idempotency_key,
        description = transaction.description,
        to_user_id = transaction.to_user_id
    )
    temp_idempotent = await get_transaction (transaction.idempotency_key, db) 
    if temp_idempotent is not None:
        return temp_idempotent
        
    temp_status = await buy_operation(get_user, payment.amount, db)
    if temp_status == PaymentStatus.FAILED:
        payment.status = temp_status

    else:
        temp = await refill_operation(payment.to_user_id, payment.amount, db)
        if temp == PaymentStatus.FAILED:
            payment.status = temp
        else:
            payment.status = temp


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
    db: AsyncSession = Depends(get_db)
    ):
    stmt = select(Payment).where(Payment.user_id == get_user.id)
    result = await db.execute(stmt)
    print (stmt)
    transactions = result.scalars().all()
    return transactions

@router.post("/transaction_terminal",
    response_model=Transaction,
    status_code=status.HTTP_201_CREATED,
    summary="Пополнение транзакции терминала"
)
async def transaction_terminal(user:Transaction, db: AsyncSession = Depends(get_db),):
    temp = await refill_operation(user.to_user_id, user.amount, db)
    # db.add(temp)
    await db.commit()
    # await db.refresh(temp)
    return user