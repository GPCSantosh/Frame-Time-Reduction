import subprocess
import os

# ✅ Existing function (DO NOT CHANGE)
def extract_frames(video_path: str, out_dir: str, fps: int = 1) -> int:
    os.makedirs(out_dir, exist_ok=True)

    ffmpeg_path = r"C:\Users\DELL\Downloads\ffmpeg-8.1-essentials_build\ffmpeg-8.1-essentials_build\bin\ffmpeg.exe"

    cmd = [
        ffmpeg_path,
        "-i", video_path,
        "-vf", f"fps={fps},scale=160:90",
        "-q:v", "2",
        os.path.join(out_dir, "frame_%05d.jpg"),
        "-y"
    ]

    subprocess.run(cmd, check=True)

    frames = [f for f in os.listdir(out_dir) if f.endswith(".jpg")]
    return len(frames)


# 🔥 NEW FUNCTION (FOR 1-SECOND VIDEO CLIPS)
def split_video_into_seconds(video_path: str, out_dir: str) -> int:
    """
    Split video into 1-second clips.
    Returns number of clips generated.
    """

    os.makedirs(out_dir, exist_ok=True)

    ffmpeg_path = r"C:\Users\DELL\Downloads\ffmpeg-8.1-essentials_build\ffmpeg-8.1-essentials_build\bin\ffmpeg.exe"

    output_pattern = os.path.join(out_dir, "clip_%05d.mp4")

    cmd = [
        ffmpeg_path,
        "-i", video_path,
        "-c", "copy",           # no re-encoding (fast)
        "-map", "0",
        "-segment_time", "1",   # 🔥 1 second each
        "-f", "segment",
        "-reset_timestamps", "1",
        output_pattern,
        "-y"
    ]

    print("Splitting video into 1-second clips...")
    subprocess.run(cmd, check=True)

    clips = [f for f in os.listdir(out_dir) if f.endswith(".mp4")]

    print(f"Total clips created: {len(clips)}")

    return len(clips)

