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
        # Validate file type
        allowed_extensions = {".mp4", ".avi", ".mov", ".mkv", ".webm"}
        suffix = os.path.splitext(file.filename)[-1].lower()
        if suffix not in allowed_extensions:
            raise HTTPException(status_code=400, detail="Only video files (.mp4, .avi, .mov, .mkv, .webm) are allowed")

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
        
        # Count clips
        clip_files = [f for f in os.listdir(clips_dir) if f.endswith('.mp4')]
        total_clips = len(clip_files)

        # ✅ Build sprites (existing logic)
        sheets = build_sprites(dirs["frames"], dirs["sprites"])

        # ✅ Build VTT file
        vtt_path = os.path.join(dirs["base"], "preview.vtt")
        base_url = str(request.base_url).rstrip("/") + f"/outputs/{video_id}/sprites"

        build_vtt(sheets, total_frames, vtt_path, base_url)

        # Count keyframes
        kf_dir = os.path.join(dirs["base"], "keyframes")
        keyframe_count = len([f for f in os.listdir(kf_dir) if f.endswith('.jpg')]) if os.path.exists(kf_dir) else 0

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
            total_clips=total_clips,
            total_keyframes=keyframe_count,
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/status/{video_id}")
def preview_status(video_id: str):
    """Check if preview files exist for a given video_id."""
    vtt = f"outputs/{video_id}/preview.vtt"
    clips_dir = f"outputs/{video_id}/clips"
    kf_dir = f"outputs/{video_id}/keyframes"
    frames_dir = f"outputs/{video_id}/frames"
    sprites_dir = f"outputs/{video_id}/sprites"
    
    # Count files
    clip_count = len([f for f in os.listdir(clips_dir) if f.endswith('.mp4')]) if os.path.exists(clips_dir) else 0
    kf_count = len([f for f in os.listdir(kf_dir) if f.endswith('.jpg')]) if os.path.exists(kf_dir) else 0
    frame_count = len([f for f in os.listdir(frames_dir) if f.endswith('.jpg')]) if os.path.exists(frames_dir) else 0
    sprite_count = len([f for f in os.listdir(sprites_dir) if f.endswith('.png')]) if os.path.exists(sprites_dir) else 0
    
    # Video is ready if we have at least 1 clip (0-indexed)
    video_ready = clip_count > 0
    
    return {
        "video_id": video_id,
        "vtt_ready": os.path.exists(vtt),
        "video_ready": video_ready,
        "vtt_path": None,  # No longer needed
        "clip_path": None,  # No longer needed
        "total_frames": frame_count,
        "total_clips": clip_count,
        "total_keyframes": kf_count,
        "total_sprites": sprite_count,
    }