import os
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.decomposition import PCA
from sklearn.manifold import TSNE
from sklearn.cluster import KMeans
from sklearn.metrics.pairwise import cosine_similarity
import cv2

# -----------------------------
# LOAD FRAMES
# -----------------------------
def load_frames(frames_dir):
    frame_paths = sorted([
        os.path.join(frames_dir, f)
        for f in os.listdir(frames_dir)
        if f.endswith(".jpg")
    ])

    images = []
    for path in frame_paths:
        img = cv2.imread(path)
        img = cv2.resize(img, (64, 64))
        images.append(img.flatten())

    return np.array(images), frame_paths


# -----------------------------
# COUNT FILES (FIXED SUMMARY)
# -----------------------------
def get_counts(base_dir):
    frames_dir = os.path.join(base_dir, "frames")
    clips_dir = os.path.join(base_dir, "clips")
    keyframes_dir = os.path.join(base_dir, "keyframes")

    total_frames = len([f for f in os.listdir(frames_dir) if f.endswith(".jpg")]) if os.path.exists(frames_dir) else 0
    total_clips = len([f for f in os.listdir(clips_dir) if f.endswith(".mp4")]) if os.path.exists(clips_dir) else 0
    total_keyframes = len([f for f in os.listdir(keyframes_dir) if f.endswith(".jpg")]) if os.path.exists(keyframes_dir) else 0

    return total_frames, total_clips, total_keyframes


# -----------------------------
# SUMMARY GRAPH (FIXED)
# -----------------------------
def plot_summary(base_dir):
    total_frames, total_clips, total_keyframes = get_counts(base_dir)

    print("\n===== FINAL SUMMARY =====")
    print(f"Frames: {total_frames}")
    print(f"Clips: {total_clips}")
    print(f"Keyframes: {total_keyframes}")

    categories = ["Frames", "Clips", "Keyframes"]
    values = [total_frames, total_clips, total_keyframes]

    plt.figure()
    bars = plt.bar(categories, values)

    plt.title("Video Processing Summary (Final)")
    plt.xlabel("Category")
    plt.ylabel("Count")

    for bar in bars:
        height = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2, height, str(int(height)),
                 ha='center', va='bottom')

    plt.show()

    return total_frames


# -----------------------------
# MOTION DETECTION
# -----------------------------
def compute_motion(frame_paths):
    motion = [0]
    prev = cv2.imread(frame_paths[0], cv2.IMREAD_GRAYSCALE)

    for path in frame_paths[1:]:
        curr = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
        diff = np.mean(cv2.absdiff(prev, curr))
        motion.append(diff)
        prev = curr

    return np.array(motion)


# -----------------------------
# EMBEDDING VISUALIZATION
# -----------------------------
def plot_embeddings(embeddings):
    pca = PCA(n_components=2)
    reduced = pca.fit_transform(embeddings)

    plt.figure()
    plt.scatter(reduced[:, 0], reduced[:, 1])
    plt.title("Embedding Visualization (PCA)")
    plt.xlabel("Component 1")
    plt.ylabel("Component 2")
    plt.show()

    tsne = TSNE(n_components=2, random_state=42)
    reduced_tsne = tsne.fit_transform(embeddings)

    plt.figure()
    plt.scatter(reduced_tsne[:, 0], reduced_tsne[:, 1])
    plt.title("Embedding Visualization (t-SNE)")
    plt.xlabel("Dim 1")
    plt.ylabel("Dim 2")
    plt.show()


# -----------------------------
# K-MEANS CLUSTERING
# -----------------------------
def plot_kmeans(embeddings, k=5):
    kmeans = KMeans(n_clusters=k, random_state=42, n_init="auto")
    labels = kmeans.fit_predict(embeddings)

    pca = PCA(n_components=2)
    reduced = pca.fit_transform(embeddings)

    plt.figure()
    plt.scatter(reduced[:, 0], reduced[:, 1], c=labels)
    plt.title("K-Means Clustering")
    plt.xlabel("Component 1")
    plt.ylabel("Component 2")
    plt.show()

    return labels


# -----------------------------
# ELBOW METHOD
# -----------------------------
def plot_elbow(embeddings):
    inertias = []
    K_range = range(1, 11)

    for k in K_range:
        km = KMeans(n_clusters=k, random_state=42, n_init="auto")
        km.fit(embeddings)
        inertias.append(km.inertia_)

    plt.figure()
    plt.plot(K_range, inertias, marker='o')
    plt.title("Elbow Method")
    plt.xlabel("Number of Clusters (K)")
    plt.ylabel("Inertia")
    plt.show()


# -----------------------------
# SIMILARITY HEATMAP
# -----------------------------
def plot_similarity(embeddings):
    sim_matrix = cosine_similarity(embeddings)

    plt.figure(figsize=(8, 6))
    sns.heatmap(sim_matrix, cmap="viridis")
    plt.title("Frame Similarity Heatmap")
    plt.show()


# -----------------------------
# MOTION GRAPH
# -----------------------------
def plot_motion(motion_values):
    plt.figure()
    plt.plot(motion_values)
    plt.title("Motion Detection")
    plt.xlabel("Frame Index")
    plt.ylabel("Motion Value")
    plt.show()


# -----------------------------
# OPTIMIZATION COMPARISON
# -----------------------------
def plot_optimization(original, reduced):
    plt.figure()
    plt.bar(["Original Frames", "Reduced Frames"], [original, reduced])
    plt.title("Optimization Comparison")
    plt.ylabel("Count")
    plt.show()

    optimization = ((original - reduced) / original) * 100
    print(f"\n🔥 Optimization Percentage: {optimization:.2f}%\n")


# -----------------------------
# MAIN FUNCTION
# -----------------------------
def run_analysis(video_id):
    base = f"outputs/{video_id}"
    frames_dir = os.path.join(base, "frames")

    if not os.path.exists(frames_dir):
        print("❌ Frames not found. Disable cleanup_frames and regenerate video.")
        return

    # 🔥 NEW: Summary graph first
    total_frames = plot_summary(base)

    embeddings, frame_paths = load_frames(frames_dir)
    motion_values = compute_motion(frame_paths)

    print("\nTotal Frames (for ML):", len(embeddings))

    plot_embeddings(embeddings)
    labels = plot_kmeans(embeddings, k=5)
    plot_elbow(embeddings)
    plot_similarity(embeddings)
    plot_motion(motion_values)

    original_count = len(embeddings)
    reduced_count = len(set(labels))

    plot_optimization(original_count, reduced_count)


# -----------------------------
# RUN
# -----------------------------
if __name__ == "__main__":
    vid = input("Enter video_id: ")
    run_analysis(vid)