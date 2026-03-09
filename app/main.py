from fastapi import FastAPI
from contextlib import asynccontextmanager

from .database import engine, Base

from .models.user import User
from .models.organization import Organization, Membership
from .models.item import Item
from .models.audit_log import AuditLog

from .routers import auth, organizations, items, chatbot

@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield

app = FastAPI(
    title="Multi-Tenant Organization Manager",
    description="A modular API with RBAC, Data Isolation, and AI Chatbot.",
    version="1.0.0",
    lifespan=lifespan
)

app.include_router(auth.router)
app.include_router(organizations.router)
app.include_router(items.router)
app.include_router(chatbot.router)