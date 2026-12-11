
import streamlit as st
import numpy as np
import threading

from streamlit_webrtc import webrtc_streamer, WebRtcMode

st.set_page_config(
    page_title="Live Speech Tracker",
    page_icon="🎙️"
)

st.title("🎙️ Live Speech Repetition Tracker")

st.write("Let's test your microphone!")

audio_data = {"level": 0.0}
audio_lock = threading.Lock()


def audio_frame_callback(frame):

    audio = frame.to_ndarray()
    audio_float = audio.astype(np.float32)

    if np.issubdtype(audio.dtype, np.integer):
        audio_float /= 32768.0

    rms = np.sqrt(np.mean(audio_float ** 2))

    with audio_lock:
        audio_data["level"] = float(rms)

    return frame


st.info("Click START and allow microphone permission.")

ctx = webrtc_streamer(
    key="microphone-test",
    mode=WebRtcMode.SENDONLY,
    audio_frame_callback=audio_frame_callback,
    media_stream_constraints={
        "video": False,
        "audio": True
    },
    async_processing=True
)

if ctx.state.playing:

    st.success("Microphone connected!")

    with audio_lock:
        level = audio_data["level"]

    st.metric("Microphone sound level", round(level, 4))

    if level > 0.001:
        st.write("🔊 Sound detected!")
    else:
        st.write("Waiting for sound...")

else:
    st.warning("Microphone is not connected yet.")

st.caption("No audio recordings are created or saved.")
