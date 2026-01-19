"""Main FastAPI application"""
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pathlib import Path
from app.routes import auth, apps, scan, users, web, reports, attachments
from app.database import engine, Base
from app.config import settings

# Create tables
Base.metadata.create_all(bind=engine)

# Create FastAPI app
app = FastAPI(
    title=settings.app_name,
    debug=settings.debug
)

# Setup Jinja2 templates
templates_dir = Path(__file__).parent / "templates"
templates_dir.mkdir(exist_ok=True)
templates = Jinja2Templates(directory=str(templates_dir))

# Setup static files
static_dir = Path(__file__).parent / "static"
static_dir.mkdir(exist_ok=True)
app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

# Store templates in app state for access in routes
app.state.templates = templates

# Include routers
app.include_router(auth.router)
app.include_router(apps.router)
app.include_router(scan.router)
app.include_router(users.router)
app.include_router(web.router)
app.include_router(reports.router)
app.include_router(attachments.router)


@app.on_event("startup")
async def startup_event():
    """Initialize app on startup"""
    from app.database import SessionLocal
    from app.services import auth_service
    
    # Create default admin user
    db = SessionLocal()
    try:
        auth_service.create_default_admin(db)
    finally:
        db.close()
    
    print(f"🚀 {settings.app_name} started!")
    print(f"📊 Dashboard: http://localhost:8000")
    print(f"👤 Default login: {settings.default_admin_username} / {settings.default_admin_password}")


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}
