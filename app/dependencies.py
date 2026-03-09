from fastapi import Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from . import models, auth
from .database import get_db

async def get_membership(
    organization_id: int,
    current_user: models.User = Depends(auth.get_current_user),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(models.Membership)
        .where(models.Membership.user_id == current_user.id)
        .where(models.Membership.organization_id == organization_id)
    )
    membership = result.scalars().first()
    if not membership:
        raise HTTPException(status_code=403, detail="You are not a member of this organization")
    return membership

async def require_admin(membership: models.Membership = Depends(get_membership)):
    if membership.role != models.RoleEnum.Admin:
        raise HTTPException(status_code=403, detail="Admin privileges required")
    return membership