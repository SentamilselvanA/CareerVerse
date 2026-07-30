import uvicorn
from fastapi import FastAPI
from agents.learning_path.router import router

app = FastAPI(title="Learning Path Planner Agent")
app.include_router(router, prefix="/api/learning-path", tags=["Learning Path"])

if __name__ == "__main__":
    uvicorn.run("agents.learning_path.main:app", host="0.0.0.0", port=8001, reload=True)
