import subprocess, os

def extract_frames(video_path: str, out_dir: str, fps: int = 1) -> int:
    """
    Extract frames from video using FFmpeg.
    Returns the total number of frames extracted.
    """
    os.makedirs(out_dir, exist_ok=True)
    cmd = [
        "ffmpeg", "-i", video_path,
        "-vf", f"fps={fps},scale=160:90",
        "-q:v", "3",
        "-f", "image2",
        os.path.join(out_dir, "frame_%05d.jpg"),
        "-y"
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"FFmpeg failed: {result.stderr}")

    frames = [f for f in os.listdir(out_dir) if f.endswith(".jpg")]
    return len(frames)