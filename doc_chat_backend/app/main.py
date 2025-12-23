from fastapi import FastAPI
from app.core.config import settings
# Import the router
from app.api.routes import router as api_router

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.PROJECT_VERSION
)

@app.get("/")
def root():
    return {"message": "Welcome to Doc Chat AI Backend", "status": "active"}

# Include the new router
app.include_router(api_router, prefix="/api/v1")