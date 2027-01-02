
from fastapi import FastAPI

from backend.api.routes import router
from backend.api.upload_routes import router as upload_router


app = FastAPI(
    title="LangGraph ChatGPT API",
    description="AI chatbot powered by LangGraph",
    version="1.0.0"
)


# Register chatbot routes
app.include_router(router)

# Register PDF upload routes
app.include_router(upload_router)


@app.get("/")
def home():
    return {
        "message": "Welcome to LangGraph ChatGPT API"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }
