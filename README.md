Knowledge-base RAG Chatbot

A Retrieval-Augmented Generation (RAG) chatbot built with FastAPI (backend) + Streamlit (frontend), which lets users upload documents (PDF/TXT), builds vector embeddings, and answers queries contextually from those docs.

Features

Upload your own PDF or TXT files

Automatic document chunking & indexing using FAISS

Embeddings via HuggingFace (local, free) to avoid API quota issues

Optionally integrate with Gemini LLM for richer responses

Chat UI powered by Streamlit, backend via FastAPI

Simple status check to know when indexing is ready

Setup & Usage

Clone the repository

git clone https://github.com/Abdullahariff/Knowledge-base-RAG-chatbot.git
cd Knowledge-base-RAG-chatbot


Install dependencies

pip install -r requirements.txt


Environment variables
If using Gemini LLM, add in .env (optional if sticking with HuggingFace only):

GEMINI_API_KEY=your_gemini_api_key_here
HUGGINGFACEHUB_API_TOKEN=your_hf_token_here


Run backend

uvicorn main:app --reload


Run frontend
In another terminal:

streamlit run app.py


Using the app

First, upload documents in the sidebar

Wait for status “ready”

Ask questions based on your docs

Project Structure
File / Folder	Purpose
main.py	FastAPI backend — handles document upload, embedding, index building, chat endpoint
app.py	Streamlit frontend — UI for uploading & chatting
requirements.txt	All Python dependencies
temp_docs/	Temporary storage of uploaded files during runtime
.gitignore	Excludes virtual env, temp files, etc.
Notes & Tips

To reduce processing and speed up embedding you can adjust the chunk size / overlap in the code.

Embeddings from HuggingFace are local; no API cost, more privacy.

If using Gemini, make sure your credentials and quotas are set properly to avoid errors.

Clean up the temp_docs/ folder from time to time to prevent storage buildup.

License & Contributing

Feel free to fork, contribute, or suggest issues. If you’d like to contribute:

Fork the repo

Create a new branch

Submit a pull request 🎉
