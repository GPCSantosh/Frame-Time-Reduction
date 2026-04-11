import streamlit as st
import requests
import os
import cv2
import numpy as np

st.set_page_config(layout="wide")

st.title("🎥 Video Optimization & Preview System")

# -----------------------------
# UPLOAD VIDEO
# -----------------------------
uploaded_file = st.file_uploader("Upload Video", type=["mp4"])

if uploaded_file:
    st.video(uploaded_file)

    if st.button("Process Video"):
        with st.spinner("Processing..."):

            files = {"file": uploaded_file.getvalue()}
            res = requests.post(
                "http://localhost:8000/api/preview/generate",
                files={"file": (uploaded_file.name, uploaded_file.getvalue(), "video/mp4")}
            )

            data = res.json()

            video_id = data["video_id"]
            st.success(f"Processed! Video ID: {video_id}")

            st.session_state["video_id"] = video_id


# -----------------------------
# LOAD PROCESSED DATA
# -----------------------------
if "video_id" in st.session_state:
    video_id = st.session_state["video_id"]

    frames_dir = f"outputs/{video_id}/frames"

    if os.path.exists(frames_dir):

        frame_files = sorted([
            f for f in os.listdir(frames_dir) if f.endswith(".jpg")
        ])

        total_frames = len(frame_files)

        st.subheader("🎯 Frame Preview (YouTube-like Scrubbing)")

        # Slider acts like hover
        frame_index = st.slider(
            "Scrub through video",
            0,
            total_frames - 1,
            0
        )

        frame_path = os.path.join(frames_dir, frame_files[frame_index])

        st.image(frame_path, caption=f"Frame {frame_index}")

        # -----------------------------
        # SHOW KEYFRAMES
        # -----------------------------
        keyframes_dir = f"outputs/{video_id}/keyframes"

        if os.path.exists(keyframes_dir):
            st.subheader("⭐ Keyframes (Optimized Output)")

            keyframes = sorted([
                os.path.join(keyframes_dir, f)
                for f in os.listdir(keyframes_dir)
                if f.endswith(".jpg")
            ])

            cols = st.columns(5)

            for i, kf in enumerate(keyframes):
                cols[i % 5].image(kf, use_container_width=True)

        # -----------------------------
        # SHOW CLIPS
        # -----------------------------
        clips_dir = f"outputs/{video_id}/clips"

        if os.path.exists(clips_dir):
            st.subheader("🎬 1-Second Video Clips")

            clips = sorted([
                os.path.join(clips_dir, f)
                for f in os.listdir(clips_dir)
                if f.endswith(".mp4")
            ])

            for clip in clips[:5]:  # show first few
                st.video(clip)

    else:
        st.warning("Frames not found. Make sure cleanup is disabled.")