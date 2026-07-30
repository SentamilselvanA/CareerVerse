import uvicorn
from fastapi import FastAPI
from agents.job_matching.router import router

app = FastAPI(title="Job Matching Agent")
app.include_router(router, prefix="/api/jobs", tags=["Job Matching"])

if __name__ == "__main__":
    uvicorn.run("agents.job_matching.main:app", host="0.0.0.0", port=8002, reload=True)
