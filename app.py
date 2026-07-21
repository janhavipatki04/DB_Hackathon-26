import streamlit as st

st.set_page_config(
    page_title="Enterprise Cloud Copilot",
    page_icon="☁️",
    layout="wide"
)

st.title("☁️ Enterprise Cloud Copilot")

st.write("Welcome to the AI Infrastructure Automation Platform!")

uploaded_file = st.file_uploader(
    "Upload Architecture Diagram",
    type=["png", "jpg", "jpeg"]
)

if uploaded_file is not None:
    st.success("Image uploaded successfully!")
    st.image(uploaded_file, caption="Uploaded Architecture", use_container_width=True)

    if st.button("Analyze Architecture"):
        st.info("🚀 This will call the Gemini Vision Agent (coming in the next step).")