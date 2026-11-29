from fastapi import HTTPException, status
from sqlalchemy import select
from app.models.models import PaymentStatus
from app.models.models import User, Payment


async def buy_operation(current_user, summ, db):
    stmt = select(User).where(User.id == current_user.id)
    result = await db.execute(stmt)
    transactions = result.scalar_one_or_none()
    if summ < 0:
        return PaymentStatus.FAILED
    if transactions is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid user",
            )
    if transactions.balance < summ:
        return PaymentStatus.FAILED
    else:
        transactions.balance -= summ
        await db.flush()
        return PaymentStatus.BALANCE_OK
        
async def refill_operation(refill_user, summ, db):
    stmt = select(User).where(User.id == refill_user)
    result = await db.execute(stmt)
    transactions = result.scalar_one_or_none()
    if transactions is None:
        return PaymentStatus.FAILED
    else:
        transactions.balance += summ
        
        await db.flush()
        return PaymentStatus.PAID      

async def get_transaction(idempotency_key, db):
    stmt = select(Payment).where(Payment.idempotency_key == idempotency_key)
    result = await db.execute(stmt)
    transactions = result.scalar_one_or_none()
    return transactions