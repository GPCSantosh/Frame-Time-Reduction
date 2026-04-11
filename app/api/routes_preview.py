from fastapi import APIRouter, UploadFile, File, HTTPException, Request
from app.models.schemas import PreviewResponse, ErrorResponse
from app.services.frame_extractor import extract_frames, split_video_into_seconds
from app.services.sprite_builder import build_sprites, build_vtt
from app.utils.file_utils import make_job_dirs, save_upload, cleanup_frames
import os
from app.services.summarizer import run_summarization


router = APIRouter()

@router.post("/generate", response_model=PreviewResponse)
async def generate_preview(request: Request,
                          file: UploadFile = File(...),
                          fps: int = 1):
    """
    Upload a video file → extract frames → build sprite sheets → split video into 1-sec clips → return VTT URL.
    """
    try:
        # ✅ Save uploaded file
        data = await file.read()
        suffix = os.path.splitext(file.filename)[-1] or ".mp4"
        video_id, video_path = save_upload(data, suffix)

        # ✅ Create directories
        dirs = make_job_dirs(video_id)

        # ✅ Extract frames (1 FPS)
        total_frames = extract_frames(video_path, dirs["frames"], fps)
        # 🔥 Generate keyframes (summary)
        keyframes_raw = run_summarization(dirs["frames"], video_id, summary_ratio=0.05)

        # Save keyframes
        kf_dir = os.path.join(dirs["base"], "keyframes")
        os.makedirs(kf_dir, exist_ok=True)

        for kf in keyframes_raw:
            dest = os.path.join(kf_dir, f"kf_{int(kf['timestamp_s']):05d}.jpg")
            import shutil
            shutil.copy(kf["frame_path"], dest)

        # 🔥 NEW: Split into 1-second video clips
        clips_dir = os.path.join(dirs["base"], "clips")
        split_video_into_seconds(video_path, clips_dir)

        # ✅ Build sprites (existing logic)
        sheets = build_sprites(dirs["frames"], dirs["sprites"])

        # ✅ Build VTT file
        vtt_path = os.path.join(dirs["base"], "preview.vtt")
        base_url = str(request.base_url).rstrip("/") + f"/outputs/{video_id}/sprites"

        build_vtt(sheets, total_frames, vtt_path, base_url)

        # ✅ Cleanup frames (optional)
        # cleanup_frames(video_id)

        # ✅ VTT URL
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