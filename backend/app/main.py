
from fastapi import FastAPI

app = FastAPI(
    title="WorkPlus AI",
    description="AI-powered Work Orchestration Platform",
    version="0.1.0",
)


@app.get("/")
def root():
    return {
        "message": "Welcome to WorkPlus AI",
        "status": "running",
        "version": "0.1.0",
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "WorkPlus AI",
    }
