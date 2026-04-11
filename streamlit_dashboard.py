import os
import numpy as np
import streamlit as st
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.decomposition import PCA
from sklearn.cluster import KMeans
from sklearn.metrics.pairwise import cosine_similarity
import cv2

st.set_page_config(page_title="Video Analysis Dashboard", layout="wide")

st.title("🎥 Video Processing Analysis Dashboard")

# -----------------------------
# GET VIDEO IDS
# -----------------------------
def get_video_ids():
    base = "outputs"
    if not os.path.exists(base):
        return []
    return [d for d in os.listdir(base) if os.path.isdir(os.path.join(base, d))]

video_ids = get_video_ids()

if not video_ids:
    st.error("No processed videos found!")
    st.stop()

video_id = st.selectbox("Select Video ID", video_ids)
base_dir = f"outputs/{video_id}"

# -----------------------------
# COUNT FILES
# -----------------------------
def get_counts(base_dir):
    frames = len(os.listdir(os.path.join(base_dir, "frames"))) if os.path.exists(os.path.join(base_dir, "frames")) else 0
    clips = len(os.listdir(os.path.join(base_dir, "clips"))) if os.path.exists(os.path.join(base_dir, "clips")) else 0
    keyframes = len(os.listdir(os.path.join(base_dir, "keyframes"))) if os.path.exists(os.path.join(base_dir, "keyframes")) else 0
    return frames, clips, keyframes

frames_count, clips_count, keyframes_count = get_counts(base_dir)

# -----------------------------
# SUMMARY METRICS
# -----------------------------
col1, col2, col3 = st.columns(3)
col1.metric("Frames", frames_count)
col2.metric("Clips", clips_count)
col3.metric("Keyframes", keyframes_count)

# -----------------------------
# BAR GRAPH
# -----------------------------
st.subheader("📊 Summary Graph")

fig, ax = plt.subplots()
categories = ["Frames", "Clips", "Keyframes"]
values = [frames_count, clips_count, keyframes_count]
ax.bar(categories, values)
ax.set_title("Video Processing Summary")
st.pyplot(fig)

# -----------------------------
# LOAD FRAMES
# -----------------------------
def load_frames(frames_dir):
    paths = sorted([os.path.join(frames_dir, f) for f in os.listdir(frames_dir) if f.endswith(".jpg")])
    images = []
    for p in paths:
        img = cv2.imread(p)
        img = cv2.resize(img, (64, 64))
        images.append(img.flatten())
    return np.array(images), paths

frames_dir = os.path.join(base_dir, "frames")

if not os.path.exists(frames_dir):
    st.warning("Frames not found. Disable cleanup and regenerate.")
    st.stop()

embeddings, frame_paths = load_frames(frames_dir)

# -----------------------------
# PCA PLOT
# -----------------------------
st.subheader("📌 Embedding Visualization (PCA)")

pca = PCA(n_components=2)
reduced = pca.fit_transform(embeddings)

fig, ax = plt.subplots()
ax.scatter(reduced[:, 0], reduced[:, 1])
ax.set_title("PCA Projection")
st.pyplot(fig)

# -----------------------------
# K-MEANS
# -----------------------------
st.subheader("🎯 K-Means Clustering")

k = st.slider("Select Number of Clusters (K)", 2, 10, 5)

kmeans = KMeans(n_clusters=k, random_state=42, n_init="auto")
labels = kmeans.fit_predict(embeddings)

fig, ax = plt.subplots()
ax.scatter(reduced[:, 0], reduced[:, 1], c=labels)
ax.set_title("Cluster Visualization")
st.pyplot(fig)

# -----------------------------
# ELBOW METHOD
# -----------------------------
st.subheader("📉 Elbow Method")

inertias = []
K_range = range(1, 11)

for i in K_range:
    km = KMeans(n_clusters=i, random_state=42, n_init="auto")
    km.fit(embeddings)
    inertias.append(km.inertia_)

fig, ax = plt.subplots()
ax.plot(K_range, inertias, marker='o')
ax.set_title("Elbow Method")
st.pyplot(fig)

# -----------------------------
# SIMILARITY HEATMAP
# -----------------------------
st.subheader("🔥 Similarity Heatmap")

sim_matrix = cosine_similarity(embeddings)

fig, ax = plt.subplots(figsize=(6, 4))
sns.heatmap(sim_matrix, cmap="viridis", ax=ax)
st.pyplot(fig)

# -----------------------------
# MOTION GRAPH
# -----------------------------
st.subheader("🏃 Motion Detection")

def compute_motion(paths):
    motion = [0]
    prev = cv2.imread(paths[0], cv2.IMREAD_GRAYSCALE)

    for p in paths[1:]:
        curr = cv2.imread(p, cv2.IMREAD_GRAYSCALE)
        diff = np.mean(cv2.absdiff(prev, curr))
        motion.append(diff)
        prev = curr

    return motion

motion = compute_motion(frame_paths)

fig, ax = plt.subplots()
ax.plot(motion)
ax.set_title("Motion Graph")
st.pyplot(fig)

# -----------------------------
# OPTIMIZATION
# -----------------------------
st.subheader("⚡ Optimization Analysis")

original = len(embeddings)
reduced = len(set(labels))

optimization = ((original - reduced) / original) * 100

fig, ax = plt.subplots()
ax.bar(["Original", "Reduced"], [original, reduced])
ax.set_title("Frame Reduction")
st.pyplot(fig)

st.success(f"🔥 Optimization: {optimization:.2f}%")