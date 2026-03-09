from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from .. import models, schemas
from ..database import get_db
from ..dependencies import get_membership

router = APIRouter(prefix="/organizations/{organization_id}/item", tags=["Items"])

@router.post("")
async def create_item(
    organization_id: int, item: schemas.ItemCreate,
    membership: models.Membership = Depends(get_membership),
    db: AsyncSession = Depends(get_db)
):
    new_item = models.Item(title=item.title, description=item.description, user_id=membership.user_id, organization_id=organization_id)
    db.add(new_item)
    await db.flush() 
    
    audit_log = models.AuditLog(organization_id=organization_id, user_id=membership.user_id, action=f"Created item '{item.title}'")
    db.add(audit_log)
    
    await db.commit()
    return {"item_id": str(new_item.id)}

@router.get("", response_model=list[schemas.ItemResponse])
async def get_items(
    organization_id: int, limit: int = 20, offset: int = 0,
    membership: models.Membership = Depends(get_membership),
    db: AsyncSession = Depends(get_db)
):
    query = select(models.Item).where(models.Item.organization_id == organization_id)
    if membership.role == models.RoleEnum.Member:
        query = query.where(models.Item.user_id == membership.user_id)
    
    query = query.limit(limit).offset(offset)
    result = await db.execute(query)
    items = result.scalars().all()
    
    audit_log = models.AuditLog(organization_id=organization_id, user_id=membership.user_id, action="Viewed items")
    db.add(audit_log)
    await db.commit()
    return items