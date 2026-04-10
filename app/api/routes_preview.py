from fastapi import APIRouter, UploadFile, File, HTTPException, Request
from app.models.schemas import PreviewResponse, ErrorResponse
from app.services.frame_extractor import extract_frames
from app.services.sprite_builder import build_sprites, build_vtt
from app.utils.file_utils import make_job_dirs, save_upload, cleanup_frames
import os

router = APIRouter()

@router.post("/generate", response_model=PreviewResponse)
async def generate_preview(request: Request,
                            file: UploadFile = File(...),
                            fps: int = 1):
    """
    Upload a video file → extract frames → build sprite sheets → return VTT URL.
    """
    try:
        data = await file.read()
        suffix = os.path.splitext(file.filename)[-1] or ".mp4"
        video_id, video_path = save_upload(data, suffix)
        dirs = make_job_dirs(video_id)

        total_frames = extract_frames(video_path, dirs["frames"], fps)
        sheets = build_sprites(dirs["frames"], dirs["sprites"])

        vtt_path = os.path.join(dirs["base"], "preview.vtt")
        base_url = str(request.base_url).rstrip("/") + f"/outputs/{video_id}/sprites"
        build_vtt(sheets, total_frames, vtt_path, base_url)

        cleanup_frames(video_id)   # free up disk space

        vtt_url = str(request.base_url).rstrip("/") + f"/outputs/{video_id}/preview.vtt"
        return PreviewResponse(
            video_id=video_id,
            status="done",
            vtt_url=vtt_url,
            sprite_count=len(sheets),
            total_frames=total_frames,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/status/{video_id}")
def preview_status(video_id: str):
    """Check if preview files exist for a given video_id."""
    vtt = f"outputs/{video_id}/preview.vtt"
    return {
        "video_id": video_id,
        "vtt_ready": os.path.exists(vtt),
        "vtt_path": vtt if os.path.exists(vtt) else None
    }