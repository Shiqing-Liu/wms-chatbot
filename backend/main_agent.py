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
MAX_ITERATIONS = int(os.environ.get("MAX_AGENT_ITERATIONS", "5"))
NO_ANSWER = (
    "I couldn't find relevant information in the knowledge base for this question. "
    "Please consult the relevant manual directly or contact your supervisor."
)

chroma_client = chromadb.PersistentClient(path=str(BASE_DIR / "chroma_data"))
collection = chroma_client.get_or_create_collection(
    "wms_docs_agent",
    metadata={"hnsw:space": "cosine"},
)
claude = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])


def chunk_markdown(text: str):
    sections = re.split(r"\n(?=## )", text)
    return [s.strip() for s in sections if len(s.strip()) > 80]


def _ingest(docs_path: str):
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


@asynccontextmanager
async def lifespan(app: FastAPI):
    docs_path = str(BASE_DIR.parent / "Documents")
    if collection.count() == 0:
        _ingest(docs_path)
        print(f"Collection created. Ingested {collection.count()} chunks from {docs_path}")
    else:
        print(f"Collection already exists. Including {collection.count()} chunks from {docs_path}")
    yield


# =============================================================================
# Tool definitions (sent to Claude API)
# =============================================================================

TOOLS = [
    {
        "name": "search_knowledge_base",
        "description": (
            "Semantic vector search over the WMS knowledge base. "
            "Use this to find relevant documentation chunks by meaning. "
            "You may call this multiple times with different or decomposed queries "
            "to gather information from different documents."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": (
                        "The search query. Can be rephrased or decomposed from the original "
                        "question to improve retrieval accuracy."
                    ),
                }
            },
            "required": ["query"],
        },
    },
    {
        "name": "keyword_search",
        "description": (
            "Exact keyword/phrase search over all document chunks. "
            "Best for looking up specific error messages, error codes, field names, "
            "or any exact terms that appear verbatim in the documentation."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "keyword": {
                    "type": "string",
                    "description": "The exact keyword or phrase to search for (case-insensitive).",
                }
            },
            "required": ["keyword"],
        },
    },
    {
        "name": "get_document_section",
        "description": (
            "Retrieve a specific section from a named document. "
            "Use this when a search result explicitly references another document and section "
            "(e.g. 'see TSG-001 Section 2'), to fetch that exact content directly."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "doc_name": {
                    "type": "string",
                    "description": "The document filename, e.g. 'TSG-001_Inbound_Troubleshooting.md'.",
                },
                "section": {
                    "type": "string",
                    "description": "The section number as a string, e.g. '2' or '4'.",
                },
            },
            "required": ["doc_name", "section"],
        },
    },
]


# =============================================================================
# Tool implementations
# =============================================================================

def search_knowledge_base(query: str, sources_seen: set) -> str:
    results = collection.query(
        query_texts=[query],
        n_results=3,
        include=["documents", "metadatas", "distances"],
    )
    chunks = results["documents"][0]
    metadatas = results["metadatas"][0]
    distances = results["distances"][0]

    passed = [
        (c, m, d)
        for c, m, d in zip(chunks, metadatas, distances)
        if d <= DISTANCE_THRESHOLD
    ]

    if not passed:
        return "No relevant results found above the confidence threshold for this query."

    output = []
    for chunk, meta, dist in passed:
        sources_seen.add(meta["source"])
        sec = meta.get("section", "")
        label = f"{meta['source']}, Section {sec}" if sec else meta["source"]
        output.append(f"[Source: {label} | cosine_dist={dist:.3f}]\n{chunk}")

    return "\n\n---\n\n".join(output)


def keyword_search(keyword: str, sources_seen: set) -> str:
    all_data = collection.get(include=["documents", "metadatas"])
    keyword_lower = keyword.lower()

    matches = []
    for doc, meta in zip(all_data["documents"], all_data["metadatas"]):
        if keyword_lower in doc.lower():
            sources_seen.add(meta["source"])
            sec = meta.get("section", "")
            label = f"{meta['source']}, Section {sec}" if sec else meta["source"]
            matches.append(f"[Source: {label}]\n{doc}")

    if not matches:
        return f"No chunks found containing '{keyword}'."

    return "\n\n---\n\n".join(matches[:5])


def get_document_section(doc_name: str, section: str, sources_seen: set) -> str:
    all_data = collection.get(include=["documents", "metadatas"])

    for doc, meta in zip(all_data["documents"], all_data["metadatas"]):
        if meta["source"] == doc_name and meta.get("section") == section:
            sources_seen.add(meta["source"])
            return f"[Source: {doc_name}, Section {section}]\n{doc}"

    # Partial match on doc_name (e.g. "TSG-001" matches "TSG-001_Inbound_Troubleshooting.md")
    for doc, meta in zip(all_data["documents"], all_data["metadatas"]):
        if doc_name.lower() in meta["source"].lower() and meta.get("section") == section:
            sources_seen.add(meta["source"])
            return f"[Source: {meta['source']}, Section {section}]\n{doc}"

    return f"Section {section} of '{doc_name}' not found in the knowledge base."


def execute_tool(name: str, inputs: dict, sources_seen: set) -> str:
    print(f"  [tool_use] {name}({inputs})")
    if name == "search_knowledge_base":
        return search_knowledge_base(inputs["query"], sources_seen)
    if name == "keyword_search":
        return keyword_search(inputs["keyword"], sources_seen)
    if name == "get_document_section":
        return get_document_section(inputs["doc_name"], inputs["section"], sources_seen)
    return f"Unknown tool: {name}"


# =============================================================================
# Agent loop
# =============================================================================

def run_agent(question: str) -> dict:
    # Pre-filter: if the closest chunk is already beyond the threshold, skip the agent loop
    pre = collection.query(query_texts=[question], n_results=1, include=["distances"])
    if not pre["distances"][0] or pre["distances"][0][0] > DISTANCE_THRESHOLD:
        return {"answer": NO_ANSWER, "sources": [], "iterations": 0}

    messages = [{"role": "user", "content": question}]
    sources_seen: set = set()

    for iteration in range(MAX_ITERATIONS):
        try:
            response = claude.messages.create(
                model="claude-sonnet-4-6",
                max_tokens=2048,
                temperature=0.2,
                system=(
                    "You are a WMS operations assistant. Use the provided tools to search "
                    "the knowledge base and answer the operator's question. "
                    "Be concise and specific. For procedural questions use numbered steps. "
                    "Only state what is explicitly found in retrieved content. "
                    "Do not infer, extrapolate, or fill in steps that are not directly stated. "
                    "Search multiple times if the first result references another document. "
                    f"If after searching you cannot find relevant information, "
                    f"respond only with: '{NO_ANSWER}'"
                ),
                tools=TOOLS,
                messages=messages,
            )
        except anthropic.APIError:
            return {
                "answer": "The assistant is temporarily unavailable. Please try again in a moment.",
                "sources": [],
                "iterations": iteration,
            }

        messages.append({"role": "assistant", "content": response.content})

        if response.stop_reason == "end_turn":
            answer = next(
                (block.text for block in response.content if hasattr(block, "text")), NO_ANSWER
            )
            return {
                "answer": answer,
                "sources": list(sources_seen),
                "iterations": iteration + 1,
            }

        # stop_reason == "tool_use": execute every tool call in this turn
        tool_results = []
        for block in response.content:
            if block.type != "tool_use":
                continue
            result = execute_tool(block.name, block.input, sources_seen)
            tool_results.append({
                "type": "tool_result",
                "tool_use_id": block.id,
                "content": result,
            })

        messages.append({"role": "user", "content": tool_results})

    return {"answer": NO_ANSWER, "sources": list(sources_seen), "iterations": MAX_ITERATIONS}


# =============================================================================
# FastAPI app
# =============================================================================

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
    result = run_agent(req.question)
    if "error" in result:
        return JSONResponse(status_code=503, content={"error": result["answer"]})
    return {"answer": result["answer"], "sources": result["sources"]}


@app.get("/health")
def health():
    return {"status": "ok"}


app.mount("/", StaticFiles(directory=str(BASE_DIR / "static"), html=True), name="static")

print("Starting agent-based FastAPI application...")
print(f"Max agent iterations: {MAX_ITERATIONS}")
print(f"Distance threshold: {DISTANCE_THRESHOLD}")

# =============================================================================
# Manual test (python main_agent.py)
# =============================================================================

if __name__ == "__main__":
    if collection.count() == 0:
        _ingest(str(BASE_DIR.parent / "Documents"))
        print(f"Ingested {collection.count()} chunks")

    test_questions = [
        ("强相关",   "What do I do if the carrier seal number does not match the delivery note?"),
        ("跨文档",   "A pallet was placed in a bin without scanning. What is the consequence and how is it corrected?"),
        ("完全无关", "What is the stock price of Apple today?"),
    ]

    for label, question in test_questions:
        print(f"\n{'='*60}")
        print(f"[{label}] {question}")
        print(f"{'='*60}")
        result = run_agent(question)
        print(f"iterations: {result['iterations']}")
        print(f"answer: {result['answer'][:200]}...")
        print(f"sources: {result['sources']}")
