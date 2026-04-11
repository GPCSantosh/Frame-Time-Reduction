from pydantic import BaseModel, Field
from typing import List, Optional

# ── Request bodies ──────────────────────────────────────────

class PreviewRequest(BaseModel):
    video_id: str = Field(..., description="Unique ID for this video job")
    fps: int = Field(1, ge=1, le=5, description="Frames per second to extract")

class SummaryRequest(BaseModel):
    video_id: str
    summary_ratio: float = Field(0.05, ge=0.01, le=0.5,
                                  description="Fraction of frames to keep as keyframes")

# ── Response bodies ─────────────────────────────────────────

class PreviewResponse(BaseModel):
    video_id: str
    status: str                  # "done" | "error"
    vtt_url: str                 # URL to fetch the WebVTT index
    sprite_count: int            # number of sprite sheet files generated
    total_frames: int
    total_clips: int = 0         # number of 1-second video clips
    total_keyframes: int = 0     # number of keyframes extracted
    message: Optional[str] = None

class Keyframe(BaseModel):
    frame_index: int
    timestamp_s: int
    cluster_id: int
    image_url: str               # URL to the keyframe JPEG

class SummaryResponse(BaseModel):
    video_id: str
    status: str
    total_frames: int
    keyframe_count: int
    keyframes: List[Keyframe]
    message: Optional[str] = None

class ErrorResponse(BaseModel):
    status: str = "error"
    detail: str