# Design Doc: WMS Operations Assistant (RAG Chatbot)

**Customer:** PSI Logistics (warehouse operations team)
**Status:** Draft v1
**Last updated:** 2026-06-09

---

## 1. Overview

### 1.1 Problem Statement
Warehouse operations staff spend significant time searching through WMS
manuals, SOPs, and troubleshooting guides to resolve day-to-day operational
questions. Documents are long, scattered across formats, and not searchable by
intent. New operators face a steep learning curve; experienced operators waste
time on repetitive lookups.

### 1.2 Goal
Build a production-ready WMS documentation assistant with two interaction
modes:

- **Reactive mode (chatbot):** the operator asks a natural language question
  and receives a grounded, cited answer from the knowledge base.
- **Proactive mode (context-aware panel):** the system detects which WMS
  functional area the operator is currently working in and automatically
  surfaces relevant document snippets — without requiring the operator to ask
  anything.

Both modes share the same RAG pipeline.

### 1.3 Users & Workflow
- **Primary users:** Warehouse operators and supervisors who need quick
  answers about WMS procedures, configurations, and troubleshooting.
  **End customers do not interact with the system.**
- **Reactive workflow:** The operator types a natural language question into
  the chat interface; the system retrieves relevant passages and generates a
  cited answer. The operator can ask follow-up questions in the same session.
- **Proactive workflow:** The operator selects their current WMS functional
  area (e.g. Picking, Goods Receipt, Configuration) from a sidebar menu. The
  system immediately retrieves and displays the most relevant document snippets
  for that area — no question required. The operator can then switch to chat
  mode to ask follow-ups.

### 1.4 Scope
- **One session corresponds to one operator conversation.** Multi-turn
  dialogue is supported within a session; sessions are independent.
- The LLM answers questions **grounded in the uploaded knowledge base only**.
  It does **not** generate answers from general world knowledge when no
  relevant document is found — it says so explicitly instead.
- The proactive mode uses the **selected functional area name** as the
  retrieval signal. It does not read live WMS application state (that would
  require deep UI integration, which is out of scope for v1).
- Out of scope: direct WMS system integration, live inventory queries,
  operator authentication, role-based access control.

---

## 2. Inputs

### 2.1 Runtime Input — Operator Query

Data entered by the operator through the chat interface or sidebar selection.

| Field | Type | Mode | Notes |
|---|---|---|---|
| Question | string | Reactive only | Required in reactive mode; natural language; 1–2000 characters |
| Page Context | enum | Proactive only | Selected WMS functional area; replaces free-text query as retrieval signal |
| Session ID | UUID | Both | Auto-generated per browser session; groups conversation turns |

**Page Context values (v1):**
`Goods Receipt` · `Putaway` · `Picking` · `Goods Issue` · `Inventory Management` · `Configuration`

> **Open question:** confirm whether operators need to filter answers by
> document category (e.g. "only search picking SOPs"), and whether a
> session should persist across browser reloads.

### 2.2 Offline Input — Knowledge Base Documents

Documents ingested by an admin before deployment. Not entered at runtime.

| Source type | Format | Notes |
|---|---|---|
| WMS operation manuals | PDF or Markdown (.md) | Primary source; multi-section, 50–300 pages |
| Standard Operating Procedures (SOPs) | PDF, plain text, or Markdown (.md) | Shorter; process-specific |
| Troubleshooting guides | PDF, plain text, or Markdown (.md) | FAQ-style or decision-tree format |
| Release notes / changelogs | Plain text or Markdown (.md) | Version-specific behaviour |

> **Assumption (to confirm):** all documents are text-based PDFs. Scanned
> image PDFs requiring OCR are out of scope for v1.

---

## 3. Functional Requirements

| Feature | Required | Notes |
|---|---|---|
| Chat interface (reactive mode) | ✅ | Operator types question; answer displayed inline |
| Context-aware sidebar (proactive mode) | ✅ | Operator selects WMS area; relevant snippets auto-displayed |
| Input validation | ✅ | Query validated before retrieval (non-empty, length, encoding) |
| Document ingestion pipeline | ✅ | Admin uploads docs; system chunks, embeds, stores |
| Semantic retrieval | ✅ | Top-k relevant chunks fetched per query or page context |
| Grounded answer generation (LLM) | ✅ | Core value; answer must cite source documents |
| Source citation display | ✅ | Each answer shows which document/section it drew from |
| Multi-turn conversation | ✅ | Follow-up questions use conversation history as context |
| No-answer fallback | ✅ | Explicit message when no relevant document is found |
| Conversation history storage | ✅ | Turns stored per session in database |

---

## 4. Answer Output Requirements

Every generated answer **must satisfy the following**:

1. **Grounded** — every factual claim must be traceable to a retrieved chunk.
   The LLM must not add information absent from the retrieved context.
2. **Cited** — the response includes one or more source references in the
   format: `[Source: <document name>, Section <X>]`.
3. **Honest fallback** — if no relevant chunk is retrieved above the
   confidence threshold, the system responds:
   > *"I couldn't find relevant information in the knowledge base for this
   > question. Please consult the relevant manual directly or contact your
   > supervisor."*
4. **Concise** — answers are direct and operational. No unnecessary
   preamble. Target length: 3–8 sentences for factual questions;
   numbered steps for procedural questions.

> **Open question:** request 2–3 sample real operator questions and ideal
> answers to anchor prompt design and set the tone/format baseline.

---

## 5. Retrieval & Integrity Rules

### 5.1 Query Validation

Validation runs before any retrieval. Failures return an inline error message;
nothing is sent to the retrieval or LLM layer.

| Scenario | Handling | Reason |
|---|---|---|
| Empty query | ❌ ERROR — block | No input to process |
| Query exceeds 2000 characters | ❌ ERROR — block | Likely a paste error; not an operator question |
| Query contains only special characters / numbers | ⚠️ WARNING — shown inline | Probably a mis-type; user may still submit |

### 5.2 Retrieval Confidence

| Scenario | Handling | Reason |
|---|---|---|
| Top retrieved chunk similarity score < threshold | No-answer fallback response | Prevents hallucinated answers from low-quality retrieval |
| Retrieved chunks from multiple conflicting documents | Answer includes all sources; flags potential conflict | Version mismatch between docs |

> **Assumption:** similarity threshold set at cosine similarity ≥ 0.75 during
> development; to be calibrated against real operator queries.

### 5.3 Knowledge Base Integrity

| Scenario | Handling | Reason |
|---|---|---|
| Same document uploaded twice (same filename + hash) | ❌ ERROR — block re-ingestion | Prevents duplicate chunks inflating retrieval |
| Updated document (same filename, different hash) | ⚠️ WARNING — confirm to replace | Intentional version update vs. accidental overwrite |
| Document ingestion fails mid-way | Partial chunks rolled back; ERROR logged | No corrupted partial documents in vector store |

---

## 6. Production-Ready Requirements (Non-Functional)

| Requirement | Meaning |
|---|---|
| Every query is validated | No unvalidated input reaches retrieval or LLM |
| Retrieval integrity rules always enforced | Duplicate docs and low-confidence answers always handled |
| Errors are safe, clear, and contained | No crashes, no internal stack traces exposed to user |
| Code is modular and navigable | Ingestion, retrieval, generation, and API layers are separated |
| Critical logic covered by automated tests | Query validation, retrieval pipeline, fallback logic tested |
| Project runs end-to-end out of the box | Single-command setup (`docker compose up`); full flow works |
| All LLM calls are observable | Every request/response logged via LangSmith + structured JSON |

---

## 7. Proposed System Architecture

### 7.1 Two Subsystems

The project has two independent subsystems that share the vector database:

```
┌─────────────────────────────────┐
│  OFFLINE: Knowledge Base Ingest │
│                                 │
│  Admin uploads PDF/text docs    │
│         │                       │
│         ▼                       │
│  [ Document Chunking ]          │
│         │                       │
│         ▼                       │
│  [ Embedding Model ]            │
│         │                       │
│         ▼                       │
│  [ Vector Store (ChromaDB) ]    │
└─────────────────────────────────┘
              │ (shared)
              ▼
┌──────────────────────────────────────────────────────┐
│  ONLINE: Query & Answer                              │
│                                                      │
│  REACTIVE mode          │  PROACTIVE mode            │
│  Operator types         │  Operator selects          │
│  a question             │  WMS area from sidebar     │
│         │               │         │                  │
│         ▼               │         ▼                  │
│  [ Input Validation ]   │  [ Page Context Signal ]   │
│    ──► ERROR on fail    │    (no validation needed)  │
│         │               │         │                  │
│         └───────────────┴─────────┘                  │
│                         │                            │
│                         ▼                            │
│              [ Semantic Retrieval ]                  │
│               top-k chunks from vector DB            │
│                         │                            │
│                         ▼                            │
│              [ Confidence Check ]──► fallback        │
│                         │                            │
│                         ▼                            │
│              [ LLM Generation (Claude API) ]         │
│               context + history + query              │
│                         │                            │
│                         ▼                            │
│              [ Answer + Source Citations ]           │
│               chat panel (reactive)                  │
│               sidebar snippets (proactive)           │
└──────────────────────────────────────────────────────┘
```

### 7.2 Tech Stack

| Component | Technology | Rationale |
|---|---|---|
| LLM | Anthropic Claude API (claude-sonnet-4) | Best-in-class instruction following; JSON-structured output |
| RAG framework | LangChain | Industry standard; handles chunking, retrieval chain, memory |
| Embedding model | OpenAI `text-embedding-3-small` | Cost-efficient; strong semantic retrieval |
| Vector store | ChromaDB | Local, zero-config; sufficient for portfolio scale |
| Backend API | FastAPI | Consistent with existing MLOps experience; async support |
| Conversation DB | PostgreSQL | Stores session turns; reliable relational store for structured turn data |
| Frontend | React (simple chat UI) | Single-page; no framework needed beyond React |
| Deployment | Docker + GCP Cloud Run | Single-command setup; auto-scaling |
| Observability | LangSmith + structured JSON logs | Traces every LLM call; required for debugging RAG quality |
| Testing | pytest + GitHub Actions CI | Covers validation, retrieval, fallback, integration |

---

## 8. Open Questions

| Priority | Question |
|---|---|
| ⭐⭐⭐ | Can you provide 2–3 sample real operator questions and ideal reference answers to anchor prompt design? |
| ⭐⭐⭐ | Which documents should form the v1 knowledge base — full WMS manual, subset, or specific SOP categories? |
| ⭐⭐ | Should conversation history persist across sessions (requires login), or is each browser session independent? |
| ⭐⭐ | Is there a maximum acceptable response latency? (RAG + LLM adds ~3–6 s; acceptable?) |
| ⭐ | Are any documents confidential, requiring access control on the knowledge base? |
| ⭐ | Should operators be able to give thumbs-up/down feedback on answers, to support future fine-tuning? |

---

## 9. Out of Scope (v1)

- Direct integration with live WMS system (inventory levels, order status, etc.)
- Real-time data queries (answers are based on static documents only)
- Operator authentication and role-based document access
- Automated knowledge base refresh from a CMS or document management system
- Fine-tuning the LLM on WMS-specific data
- Mobile-optimised interface
- Multi-language support (v1: English only)
