import os
import numpy as np
from sklearn.cluster import KMeans
from sklearn.metrics import pairwise_distances_argmin_min
from app.models.clip_model import embed_frames

def run_summarization(frames_dir: str, video_id: str,
                      summary_ratio: float = 0.05) -> list[dict]:
    frame_paths = sorted([
        os.path.join(frames_dir, f)
        for f in os.listdir(frames_dir) if f.endswith(".jpg")
    ])
    if not frame_paths:
        return []

    n = len(frame_paths)
    k = max(3, min(int(n * summary_ratio), int(n * 0.5)))

    embeddings = embed_frames(frame_paths)

    km = KMeans(n_clusters=k, random_state=42, n_init="auto")
    km.fit(embeddings)

    closest, _ = pairwise_distances_argmin_min(
        km.cluster_centers_, embeddings, metric="cosine"
    )

    results = []
    for idx in sorted(set(closest)):
        results.append({
            "frame_index": int(idx),
            "timestamp_s": int(idx),   # assumes 1-fps extraction
            "cluster_id":  int(km.labels_[idx]),
            "frame_path":  frame_paths[idx],
        })
    return sorted(results, key=lambda x: x["timestamp_s"])