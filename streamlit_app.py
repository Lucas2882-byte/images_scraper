import io
import json
import streamlit as st
from typing import List, Tuple
from vision_utils import get_vision_client, extract_labels

st.set_page_config(page_title="Photo Keywords (Google Vision)", page_icon="📷", layout="centered")

st.title("📷 Photo → Keywords")
st.caption("Google Cloud Vision + Streamlit. Upload an image to get descriptive labels/keywords.")

with st.sidebar:
    st.subheader("Settings")
    max_labels = st.slider("Max keywords", 3, 50, 10)
    min_score = st.slider("Min confidence", 0.0, 1.0, 0.5, 0.05)
    use_web_detection = st.checkbox("Include Web Detection (experimental)", value=False,
                                    help="Adds entities from Vision Web Detection when available.")

uploaded = st.file_uploader("Upload an image", type=["jpg", "jpeg", "png", "webp"]) 

if uploaded:
    st.image(uploaded, caption=f"Preview: {uploaded.name}", use_column_width=True)

    if st.button("Analyze image", type="primary"):
        with st.spinner("Calling Google Vision…"):
            try:
                client = get_vision_client()
                img_bytes = uploaded.read()
                keywords, details = extract_labels(client, img_bytes, max_labels=max_labels, min_score=min_score, include_web=use_web_detection)
            except Exception as e:
                st.error(f"Vision error: {e}")
                st.stop()

        if not keywords:
            st.warning("No keywords above the selected confidence threshold.")
        else:
            st.success("Done!")
            st.subheader("Keywords")
            st.write(", ".join(sorted(set(keywords), key=str.lower)))

            hashtags = ["#" + k.replace(" ", "").lower() for k in keywords[:20]]
            if hashtags:
                st.subheader("Hashtags (first 20)")
                st.code(" ".join(hashtags))

            with st.expander("See raw details"):
                st.json(details)

else:
    st.info("Drop a JPG/PNG/WEBP image above to begin.")

st.markdown("---")
st.caption("Tip: tweak the sliders in the sidebar to control how many keywords you get and the minimum confidence score.")
