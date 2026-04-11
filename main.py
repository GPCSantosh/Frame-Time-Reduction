from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes_preview import router as preview_router
from app.api.routes_summary import router as summary_router
import os, uvicorn
from dotenv import load_dotenv

load_dotenv()
os.makedirs("outputs", exist_ok=True)

app = FastAPI(title="Video Processor API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # open for browser testing
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(preview_router, prefix="/api/preview", tags=["Hover Preview"])
app.include_router(summary_router, prefix="/api/summary", tags=["Summarization"])
app.mount("/outputs", StaticFiles(directory="outputs"), name="outputs")

@app.get("/")
def health():
    return {"status": "ok", "message": "Video Processor API running"}

if __name__ == "__main__":
    uvicorn.run("main:app", host=os.getenv("HOST", "0.0.0.0"),
                port=int(os.getenv("PORT", 8000)), reload=True)
    
from fastapi.staticfiles import StaticFiles

app.mount("/outputs", StaticFiles(directory="outputs"), name="outputs")