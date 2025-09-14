import os
from typing import List
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv

from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_community.vectorstores import FAISS
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.chains import ConversationalRetrievalChain
from langchain.memory import ConversationBufferMemory
from langchain_core.prompts import ChatPromptTemplate

# For embeddings + LLM
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

app = FastAPI(title="Custom Knowledge Base Chatbot")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Globals
vectorstore = None
qa = None

# --- System instruction prompt ---
prompt = ChatPromptTemplate.from_messages(
    [
        ("system",
         "You are a helpful assistant. Answer only based on the provided context. "
         "If a question is not in the docs or is not related to the docs, say 'I don't know'. "
         "If the answer is not present, say: 'Not found in the documents.'"),
        ("human", "{question}\n\nContext:\n{context}")
    ]
)


def build_chain_from_docs(docs):
    """Split docs -> create embeddings -> build FAISS -> create ConversationalRetrievalChain"""
    global vectorstore, qa

    # Split into chunks
    splitter = RecursiveCharacterTextSplitter(chunk_size=1500, chunk_overlap=200)
    chunks = splitter.split_documents(docs)

    # ✅ HuggingFace embeddings (local, no quota issues)
    embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
    vectorstore = FAISS.from_documents(chunks, embeddings)

    # LLM (still Gemini, you can swap if needed)
    llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash", temperature=0.7)
    memory = ConversationBufferMemory(memory_key="chat_history", return_messages=True)

    # Chain with system prompt
    qa = ConversationalRetrievalChain.from_llm(
        llm=llm,
        retriever=vectorstore.as_retriever(search_kwargs={"k": 3}),
        memory=memory,
        combine_docs_chain_kwargs={"prompt": prompt},
    )


@app.post("/upload_docs")
async def upload_docs(files: List[UploadFile] = File(...)):
    if not files:
        raise HTTPException(status_code=400, detail="No files uploaded.")
    os.makedirs("temp_docs", exist_ok=True)

    docs = []
    for file in files:
        contents = await file.read()
        path = os.path.join("temp_docs", file.filename)
        with open(path, "wb") as f:
            f.write(contents)

        if path.lower().endswith(".pdf"):
            loader = PyPDFLoader(path)
        elif path.lower().endswith(".txt"):
            loader = TextLoader(path)
        else:
            continue

        docs.extend(loader.load())

    if not docs:
        raise HTTPException(status_code=400, detail="No readable documents found in upload.")

    build_chain_from_docs(docs)
    return {"status": "ok", "message": "Documents processed and vectorstore built."}


class QueryRequest(BaseModel):
    question: str


@app.post("/chat")
async def chat(request: QueryRequest):
    global qa
    if qa is None:
        raise HTTPException(status_code=400, detail="No documents processed yet. Upload files to /upload_docs first.")

    question = request.question.strip()
    basic_greetings = ["hi", "hello", "hey", "how are you?", "whats up?"]
    if question.lower() in basic_greetings:
        return {"answer": "Hello! I am an assistant specialized in the provided documents. How can I help you today?"}

    response = qa.invoke({"question": question})
    answer = response.get("answer") if isinstance(response, dict) else None
    if not answer:
        answer = response.get("output_text") if isinstance(response, dict) else None
    if not answer:
        answer = str(response)
    return {"answer": answer}


@app.get("/status")
def status():
    return {"ready": qa is not None}


@app.get("/")
def root():
    return {"message": "Custom Knowledge Base Chatbot API. POST to /upload_docs, then /chat."}
