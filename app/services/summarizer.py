import os
import cv2
import numpy as np
from sklearn.cluster import KMeans
from sklearn.metrics import pairwise_distances_argmin_min
from app.models.clip_model import embed_frames


def compute_frame_difference(frame_paths):
    """
    Compute motion difference between consecutive frames.
    """
    diffs = [0.0]

    prev = cv2.imread(frame_paths[0], cv2.IMREAD_GRAYSCALE)

    for path in frame_paths[1:]:
        curr = cv2.imread(path, cv2.IMREAD_GRAYSCALE)

        if curr is None or prev is None:
            diffs.append(0.0)
            prev = curr
            continue

        diff = np.mean(cv2.absdiff(prev, curr))
        diffs.append(diff)
        prev = curr

    return np.array(diffs, dtype=np.float32)


def run_summarization(
    frames_dir: str,
    video_id: str,
    summary_ratio: float = 0.05,
    fps: int = 1,
    coverage_interval: int = 5
) -> list[dict]:
    """
    Hybrid video summarization:
    - Keeps 1 FPS coverage
    - Uses CLIP embeddings (semantic)
    - Uses KMeans (redundancy reduction)
    - Uses motion scoring (importance)
    - Ensures temporal coverage
    """

    # 🔹 Load frame paths
    frame_paths = sorted([
        os.path.join(frames_dir, f)
        for f in os.listdir(frames_dir)
        if f.endswith(".jpg")
    ])

    if not frame_paths:
        return []

    n = len(frame_paths)

    # 🔹 Determine number of clusters
    k = max(3, min(int(n * summary_ratio), int(n * 0.5), n))

    # 🔹 Step 1: Extract semantic embeddings (CLIP)
    embeddings = embed_frames(frame_paths)

    # 🔹 Step 2: Compute motion importance
    motion_scores = compute_frame_difference(frame_paths)

    # Normalize motion scores
    if motion_scores.max() > 0:
        motion_scores = motion_scores / (motion_scores.max() + 1e-6)

    # 🔹 Step 3: K-Means clustering (semantic grouping)
    km = KMeans(n_clusters=k, random_state=42, n_init="auto")
    km.fit(embeddings)

    closest, _ = pairwise_distances_argmin_min(
        km.cluster_centers_,
        embeddings,
        metric="cosine"
    )

    selected_indices = set(closest.tolist())

    # 🔹 Step 4: Add high-motion frames (important frames)
    threshold = np.percentile(motion_scores, 75)

    for i, score in enumerate(motion_scores):
        if score > threshold:
            selected_indices.add(i)

    # 🔹 Step 5: Ensure temporal coverage (no missing segments)
    for i in range(0, n, coverage_interval):
        selected_indices.add(i)

    # 🔹 Step 6: Build final results
    results = []

    for idx in sorted(selected_indices):
        results.append({
            "frame_index": int(idx),
            "timestamp_s": int(idx),
            "cluster_id": int(km.labels_[idx]),
            "frame_path": frame_paths[idx],
            "importance_score": float(motion_scores[idx])
        })

    return sorted(results, key=lambda x: x["timestamp_s"])