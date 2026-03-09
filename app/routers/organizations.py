from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from .. import models, schemas, auth
from ..database import get_db
from ..dependencies import require_admin

router = APIRouter(prefix="/organizations", tags=["Organizations"])

@router.post("", response_model=schemas.OrganizationResponse, status_code=status.HTTP_201_CREATED)
async def create_organization(
    org: schemas.OrganizationCreate, 
    current_user: models.User = Depends(auth.get_current_user),
    db: AsyncSession = Depends(get_db)
):
    new_org = models.Organization(name=org.name)
    db.add(new_org)
    await db.flush() 
    
    membership = models.Membership(user_id=current_user.id, organization_id=new_org.id, role=models.RoleEnum.Admin)
    db.add(membership)
    
    audit_log = models.AuditLog(organization_id=new_org.id, user_id=current_user.id, action=f"Organization '{org.name}' created")
    db.add(audit_log)
    
    await db.commit()
    await db.refresh(new_org)
    return new_org

@router.post("/{organization_id}/members")
async def invite_member(
    organization_id: int,
    invite: schemas.MemberInvite,
    admin_membership: models.Membership = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(models.User).where(models.User.email == invite.email))
    user_to_add = result.scalars().first()
    if not user_to_add:
        raise HTTPException(status_code=404, detail="User not found in the system")
        
    membership_check = await db.execute(
        select(models.Membership).where(models.Membership.user_id == user_to_add.id).where(models.Membership.organization_id == organization_id)
    )
    if membership_check.scalars().first():
        raise HTTPException(status_code=400, detail="User is already a member")

    new_member = models.Membership(user_id=user_to_add.id, organization_id=organization_id, role=invite.role)
    db.add(new_member)
    
    audit_log = models.AuditLog(organization_id=organization_id, user_id=admin_membership.user_id, action=f"Invited user '{invite.email}'")
    db.add(audit_log)
    
    await db.commit()
    return {"message": f"User {invite.email} successfully added"}

@router.get("/{organization_id}/members/search")
async def search_members(
    organization_id: int, q: str,
    admin_membership: models.Membership = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    query = (
        select(models.User)
        .join(models.Membership)
        .where(models.Membership.organization_id == organization_id)
        .where(models.User.email.ilike(f"%{q}%"))
    )
    result = await db.execute(query)
    users = result.scalars().all()
    
    audit_log = models.AuditLog(organization_id=organization_id, user_id=admin_membership.user_id, action=f"Searched for members: '{q}'")
    db.add(audit_log)
    await db.commit()
    return [{"id": user.id, "email": user.email} for user in users]