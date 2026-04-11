from fastapi import APIRouter, UploadFile, File, HTTPException, Request
from app.models.schemas import SummaryResponse, Keyframe
from app.services.frame_extractor import extract_frames
from app.services.summarizer import run_summarization
from app.utils.file_utils import make_job_dirs, save_upload
import os, shutil

router = APIRouter()

@router.post("/generate", response_model=SummaryResponse)
async def generate_summary(request: Request,
                            file: UploadFile = File(...),
                            summary_ratio: float = 0.05):
    """
    Upload a video → extract frames → CLIP embed → K-Means cluster → return keyframes JSON.
    """
    try:
        data = await file.read()
        suffix = os.path.splitext(file.filename)[-1] or ".mp4"
        video_id, video_path = save_upload(data, suffix)
        dirs = make_job_dirs(video_id)

        total_frames = extract_frames(video_path, dirs["frames"], fps=1)
        keyframes_raw = run_summarization(dirs["frames"], video_id, summary_ratio)

        # Copy keyframe images to a named folder so they're URL-accessible
        kf_dir = os.path.join(dirs["base"], "keyframes")
        os.makedirs(kf_dir, exist_ok=True)
        base_url = str(request.base_url).rstrip("/")

        keyframes = []
        for kf in keyframes_raw:
            dest = os.path.join(kf_dir, f"kf_{kf['timestamp_s']:05d}.jpg")
            shutil.copy(kf["frame_path"], dest)
            img_url = f"{base_url}/outputs/{video_id}/keyframes/kf_{kf['timestamp_s']:05d}.jpg"
            keyframes.append(Keyframe(
                frame_index=kf["frame_index"],
                timestamp_s=kf["timestamp_s"],
                cluster_id=kf["cluster_id"],
                image_url=img_url,
            ))

        return SummaryResponse(
            video_id=video_id,
            status="done",
            total_frames=total_frames,
            keyframe_count=len(keyframes),
            keyframes=keyframes,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    

# from fastapi.middleware.cors import CORSMiddleware

# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )