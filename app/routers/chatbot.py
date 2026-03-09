from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import func
from openai import AsyncOpenAI
import os
from .. import models, schemas
from ..database import get_db
from ..dependencies import require_admin

router = APIRouter(prefix="/organizations/{organization_id}/audit-logs", tags=["Audit & AI"])

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "api_key")
client = AsyncOpenAI(api_key=GROQ_API_KEY, base_url="https://api.groq.com/openai/v1")

@router.get("", response_model=list[schemas.AuditLogResponse])
async def get_audit_logs(organization_id: int, admin_membership: models.Membership = Depends(require_admin), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(models.AuditLog).where(models.AuditLog.organization_id == organization_id))
    return result.scalars().all()

@router.post("/ask")
async def ask_chatbot(
    organization_id: int, request_data: schemas.ChatbotRequest,
    admin_membership: models.Membership = Depends(require_admin), db: AsyncSession = Depends(get_db)
):
    query = select(models.AuditLog).where(
        models.AuditLog.organization_id == organization_id,
        func.date(models.AuditLog.created_at) == func.current_date()
    )
    result = await db.execute(query)
    logs = result.scalars().all()
    
    log_text = "No actions happened today." if not logs else "\n".join([f"- Action: {log.action} at {log.created_at}" for log in logs])
    prompt = f"You are an AI assistant for an admin. Here are today's logs:\n{log_text}\nAnswer: {request_data.question}"
    
    if request_data.stream:
        async def generate():
            stream = await client.chat.completions.create(model="llama-3.1-8b-instant", messages=[{"role": "user", "content": prompt}], stream=True)
            async for chunk in stream:
                if chunk.choices[0].delta.content is not None:
                    yield chunk.choices[0].delta.content
        return StreamingResponse(generate(), media_type="text/event-stream")
    else:
        response = await client.chat.completions.create(model="llama-3.1-8b-instant", messages=[{"role": "user", "content": prompt}])
        return {"answer": response.choices[0].message.content}