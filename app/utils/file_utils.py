import os, shutil, uuid

OUTPUTS_DIR = os.getenv("OUTPUTS_DIR", "outputs")

def make_job_dirs(video_id: str) -> dict:
    """Create and return paths for a job."""
    base   = os.path.join(OUTPUTS_DIR, video_id)
    frames = os.path.join(base, "frames")
    sprites = os.path.join(base, "sprites")
    os.makedirs(frames, exist_ok=True)
    os.makedirs(sprites, exist_ok=True)
    return {"base": base, "frames": frames, "sprites": sprites}

def save_upload(file_bytes: bytes, suffix: str = ".mp4") -> tuple[str, str]:
    """Save uploaded bytes to a temp file, return (video_id, filepath)."""
    video_id = str(uuid.uuid4())[:8]
    path = os.path.join(OUTPUTS_DIR, f"{video_id}_input{suffix}")
    os.makedirs(OUTPUTS_DIR, exist_ok=True)
    with open(path, "wb") as f:
        f.write(file_bytes)
    return video_id, path

def cleanup_frames(video_id: str):
    """Delete raw frame images after sprites are built (saves disk space)."""
    frames_dir = os.path.join(OUTPUTS_DIR, video_id, "frames")
    if os.path.exists(frames_dir):
        shutil.rmtree(frames_dir)