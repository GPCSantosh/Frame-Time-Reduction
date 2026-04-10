import os, math
from PIL import Image

THUMB_W, THUMB_H, COLS = 160, 90, 10

def build_sprites(frames_dir: str, sprites_dir: str) -> list[str]:
    frames = sorted(f for f in os.listdir(frames_dir) if f.endswith(".jpg"))
    sheets, idx = [], 0
    for start in range(0, len(frames), COLS * COLS):
        chunk = frames[start: start + COLS * COLS]
        rows = math.ceil(len(chunk) / COLS)
        sheet = Image.new("RGB", (THUMB_W * COLS, THUMB_H * rows))
        for i, fname in enumerate(chunk):
            img = Image.open(os.path.join(frames_dir, fname))
            sheet.paste(img, ((i % COLS) * THUMB_W, (i // COLS) * THUMB_H))
        name = f"sprite_{idx:04d}.webp"
        sheet.save(os.path.join(sprites_dir, name), "WEBP", quality=75)
        sheets.append(name)
        idx += 1
    return sheets

def build_vtt(sheets: list[str], total_frames: int,
              vtt_path: str, base_url: str):
    def fmt(s):
        return f"{s//3600:02d}:{(s%3600)//60:02d}:{s%60:02d}.000"

    with open(vtt_path, "w") as f:
        f.write("WEBVTT\n\n")
        for i in range(total_frames):
            si = i // (COLS * COLS)
            ti = i % (COLS * COLS)
            x, y = (ti % COLS) * THUMB_W, (ti // COLS) * THUMB_H
            url = f"{base_url}/{sheets[si]}#xywh={x},{y},{THUMB_W},{THUMB_H}"
            f.write(f"{fmt(i)} --> {fmt(i+1)}\n{url}\n\n")