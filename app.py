import streamlit as st
import requests

API_BASE = "http://127.0.0.1:8000"  # adjust if backend runs elsewhere

st.set_page_config(page_title="📚 Custom Knowledge Base Chatbot", page_icon="🤖", layout="wide")

st.markdown("<h1 style='text-align: center; color: #4CAF50;'>📚 Knowledge Base Chatbot</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center; color: gray;'>Upload your documents and ask questions from them.</p>", unsafe_allow_html=True)

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# Sidebar: upload & process
with st.sidebar:
    st.markdown("### 📂 Upload Your Docs (PDF / TXT)")
    uploaded_files = st.file_uploader("Choose files", accept_multiple_files=True, type=["pdf", "txt"])
    if uploaded_files:
        if st.button("Upload and process documents"):
            files_payload = []
            for f in uploaded_files:
                # f.type is the MIME type provided by streamlit
                mime = f.type or ("application/pdf" if f.name.lower().endswith(".pdf") else "text/plain")
                files_payload.append(("files", (f.name, f.getvalue(), mime)))
            with st.spinner("Uploading and building index (this can take a while)..."):
                try:
                    r = requests.post(f"{API_BASE}/upload_docs", files=files_payload, timeout=300)
                    if r.status_code == 200:
                        st.success("✅ Documents processed! You can now ask questions.")
                    else:
                        st.error(f"Upload failed: {r.status_code} — {r.text}")
                except Exception as e:
                    st.error(f"Upload error: {e}")
    st.markdown("---")
    st.caption("Built with ❤️ using Streamlit")

# Check backend status (ready = index built)
try:
    ready = requests.get(f"{API_BASE}/status", timeout=10).json().get("ready", False)
except Exception:
    ready = False

# Chat UI / gating
if not ready:
    st.info("Please upload and process your documents in the sidebar first to enable the chatbot.")
else:
    # render chat history
    for msg in st.session_state.chat_history:
        st.chat_message(msg["role"]).markdown(msg["content"])

    # input
    user_input = st.chat_input("Ask a question from your documents...")
    if user_input:
        st.chat_message("user").markdown(user_input)
        st.session_state.chat_history.append({"role": "user", "content": user_input})

        try:
            r = requests.post(f"{API_BASE}/chat", json={"question": user_input}, timeout=60)
            if r.status_code == 200:
                answer = r.json().get("answer", "No answer received.")
            else:
                answer = f"⚠️ Error {r.status_code}: {r.text}"
        except Exception as e:
            answer = f"❌ Could not connect to backend: {e}"

        st.chat_message("assistant").markdown(answer)
        st.session_state.chat_history.append({"role": "assistant", "content": answer})
