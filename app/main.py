from fastapi import FastAPI
from app.core.database import engine
from app.core.models import Base

# --- STEP 1: REGISTRATION ---
# Import models to register with Base
from app.modules.auth.models import User, AdminUser
from app.modules.tickets.models import Tickets, TicketChat, TicketActivity, TicketAttachment
from app.modules.dashboard.models import DashboardAlert


# --- STEP 2: TABLE CREATION ---
Base.metadata.create_all(bind=engine)

# --- STEP 3: CREATE APP ---
app = FastAPI(title="Support Ticket API")

# --- STEP 4: ROUTERS ---
# Auth - Public authentication (register, login)
from app.modules.auth.router import router as auth_router

# Admin - Admin-only operations (user management)
from app.modules.auth.admin_router import router as admin_router

# Agent - Agent operations (view all tickets, manage)
from app.modules.tickets.agent_router import router as agent_router

# Client - Client operations (view own tickets, create)
from app.modules.tickets.client_router import router as client_router

from app.modules.dashboard.router import router as dashboard_router

# Register routers
app.include_router(auth_router, prefix="/auth", tags=["Auth"])
app.include_router(admin_router, tags=["Admin"])
app.include_router(agent_router, tags=["Agent"])
app.include_router(client_router, tags=["Client"])
app.include_router(dashboard_router, prefix="/dashboard", tags=["Dashboard"])



@app.get("/")
def read_root():
    return {"message": "API is online"}