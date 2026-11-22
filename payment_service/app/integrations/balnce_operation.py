from fastapi import HTTPException, status
from sqlalchemy import select
from app.models.models import PaymentStatus
from app.models.models import User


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
        await db.commit()
        await db.refresh(transactions)
        return PaymentStatus.BALANCE_OK
        
async def refill_operation(refill_user, summ, db):
    stmt = select(User).where(User.id == refill_user)
    result = await db.execute(stmt)
    transactions = result.scalar_one_or_none()
    if transactions is None:
        return PaymentStatus.FAILED
    else:
        transactions.balance += summ
        await db.commit()
        await db.refresh(transactions)
        return PaymentStatus.PAID       