import os
import glob
import re
from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
import chromadb
import anthropic
from dotenv import load_dotenv

BASE_DIR = Path(__file__).parent
load_dotenv(BASE_DIR.parent / ".env")

DISTANCE_THRESHOLD = float(os.environ.get("DISTANCE_THRESHOLD", "0.5"))
NO_ANSWER = (
    "I couldn't find relevant information in the knowledge base for this question. "
    "Please consult the relevant manual directly or contact your supervisor."
)

chroma_client = chromadb.PersistentClient(path=str(BASE_DIR / "chroma_data"))
collection = chroma_client.get_or_create_collection(
    "wms_docs",
    metadata={"hnsw:space": "cosine"},
)
claude = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])


def chunk_markdown(text: str):
    # Split on ## section headings, keep each section as one chunk
    sections = re.split(r"\n(?=## )", text)
    return [s.strip() for s in sections if len(s.strip()) > 80]


@asynccontextmanager
async def lifespan(app: FastAPI):
    docs_path = str(BASE_DIR.parent / "Documents")
    if collection.count() == 0:
        for filepath in sorted(glob.glob(f"{docs_path}/*.md")):
            filename = os.path.basename(filepath)
            with open(filepath) as f:
                content = f.read()
            chunks = chunk_markdown(content)
            for i, chunk in enumerate(chunks):
                section_match = re.match(r"^## (\d+)", chunk)
                section = section_match.group(1) if section_match else ""
                collection.add(
                    documents=[chunk],
                    metadatas=[{"source": filename, "section": section}],
                    ids=[f"{filename}__{i}"],
                )
        print(f"Collection created. Ingested {collection.count()} chunks from {docs_path}")
    else:
        print(f"Collection already exists. Including {collection.count()} chunks from {docs_path}")
    yield


app = FastAPI(lifespan=lifespan)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc):
    for error in exc.errors():
        if error["type"] == "string_too_short":
            return JSONResponse(status_code=422, content={"error": "Question cannot be empty."})
        if error["type"] == "string_too_long":
            return JSONResponse(status_code=422, content={"error": "Question must be 2000 characters or fewer."})
    return JSONResponse(status_code=422, content={"error": "Invalid input."})


class ChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)


@app.post("/chat")
def chat(req: ChatRequest):
    results = collection.query(query_texts=[req.question], n_results=5, include=["documents", "metadatas", "distances"])
    all_chunks = results["documents"][0]
    all_sources = [
        f"{m['source']}, Section {m['section']}" if m.get("section") else m["source"]
        for m in results["metadatas"][0]
    ]
    all_distances = results["distances"][0]

    for src, dist in zip(all_sources, all_distances):
        print(f"  dist={dist:.4f}  {src}")

    passed = [(c, s, d) for c, s, d in zip(all_chunks, all_sources, all_distances) if d <= DISTANCE_THRESHOLD]

    if not passed:
        return {"answer": NO_ANSWER, "sources": []}

    chunks, sources, _ = zip(*passed)

    context = "\n\n---\n\n".join(
        f"[Source: {sources[i]}]\n{chunks[i]}" for i in range(len(chunks))
    )

    try:
        response = claude.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=1024,
            temperature=0.2,
            system=(
                "You are a WMS operations assistant. Answer the operator's question "
                "using only the provided documentation context. Be concise and specific. "
                "For procedural questions use numbered steps. "
                "Only state what is explicitly written in the provided context. "
                "Do not infer, extrapolate, or fill in steps that are not directly stated. "
                f"If the context does not contain relevant information to answer the question, "
                f"respond only with: '{NO_ANSWER}'"
            ),
            messages=[
                {
                    "role": "user",
                    "content": (
                        f"Context from knowledge base:\n{context}\n\n"
                        f"Operator question: {req.question}"
                    ),
                }
            ],
        )
    except anthropic.APIError:
        return JSONResponse(
            status_code=503,
            content={"error": "The assistant is temporarily unavailable. Please try again in a moment."},
        )

    return {
        "answer": response.content[0].text,
        "sources": list(dict.fromkeys(sources)),
    }


# add for test 0921
@app.get("/health")
def health():
    return {"status": "ok"}


app.mount("/", StaticFiles(directory=str(BASE_DIR / "static"), html=True), name="static")


# test code 1117
print("Starting the FastAPI application...")
print(f"当前使用的距离度量方式: {collection.configuration['hnsw']['space']}")  # 输出当前使用的距离度量方式

if __name__ == "__main__":
    if collection.count() == 0:
        docs_path = str(BASE_DIR.parent / "Documents")
        for filepath in sorted(glob.glob(f"{docs_path}/*.md")):
            filename = os.path.basename(filepath)
            with open(filepath) as f:
                content = f.read()
            chunks = chunk_markdown(content)
            for i, chunk in enumerate(chunks):
                section_match = re.match(r"^## (\d+)", chunk)
                section = section_match.group(1) if section_match else ""
                collection.add(
                    documents=[chunk],
                    metadatas=[{"source": filename, "section": section}],
                    ids=[f"{filename}__{i}"],
                )
        print(f"Ingested {collection.count()} chunks")

    test_questions = [
        ("强相关", "What do I do if the carrier seal number does not match the delivery note?"),
        ("borderline", "How do I fix a problem with a pallet in the warehouse?"),
        ("完全无关", "What is the stock price of Apple today?"),
    ]

    for label, question in test_questions:
        print(f"\n{'='*60}")
        print(f"[{label}] {question}")
        print(f"{'='*60}")
        req = ChatRequest(question=question)
        result = chat(req)
        print(f"answer: {result['answer'][:120]}...")
        print(f"sources: {result['sources']}")