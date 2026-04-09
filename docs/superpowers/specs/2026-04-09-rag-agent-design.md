# RAG Intelligent Q&A Agent System Design

## Overview

This project will scaffold a LangChain-based RAG intelligent Q&A agent system under the current folder. The system will use a Python backend with a static web frontend, connect to DeepSeek models through environment variables already configured on the machine, and provide knowledge-base-backed question answering with citations.

The first version is intentionally scoped as a complete demo system rather than a production platform. It must be runnable locally, easy to extend, and structured so the retrieval pipeline, API layer, and frontend remain loosely coupled.

## Goals

- Build a runnable LangChain project from scratch in the current directory.
- Support local knowledge-base ingestion from project files.
- Provide a browser-based chat UI.
- Use a retrieval-backed agent rather than a plain chat endpoint.
- Return answer text with source citations.
- Keep the architecture simple enough for local development and later iteration.

## Non-Goals

- User authentication or multi-user tenancy.
- Complex multi-agent orchestration.
- Persistent conversation memory across sessions.
- Cloud deployment, Dockerization, or production hardening.
- Online document management workflows.

## Architecture

### Recommended Approach

Use a lightweight but structured monolith:

- Backend: `FastAPI`
- RAG orchestration: `LangChain`
- Vector store: `Chroma` with local persistence
- Frontend: static `HTML/CSS/JS`
- Model provider: DeepSeek via OpenAI-compatible API settings from environment variables

This keeps the system simple while preserving clear boundaries between transport, retrieval, model integration, and presentation.

### High-Level Components

1. Static frontend for chat and knowledge-base refresh
2. FastAPI application serving both API routes and static assets
3. Document ingestion pipeline for local files
4. Chroma vector index persisted on disk
5. LangChain retriever and tool-enabled agent
6. DeepSeek-backed LLM integration

## Project Structure

```text
D21-resume-makeup-plan/
  app/
    main.py
    api/
      chat.py
      ingest.py
      health.py
    core/
      config.py
      logging.py
    rag/
      loader.py
      splitter.py
      embeddings.py
      vectorstore.py
      retriever.py
      agent.py
      chains.py
    schemas/
      chat.py
      ingest.py
  data/
    docs/
    chroma/
    samples/
  web/
    index.html
    style.css
    app.js
  tests/
    test_health.py
    test_ingest.py
    test_chat.py
  .env.example
  requirements.txt
  README.md
```

## Component Responsibilities

### API Layer

- `app/main.py`: FastAPI app creation, router registration, static file mounting
- `app/api/health.py`: health and readiness routes
- `app/api/ingest.py`: endpoints for indexing local documents and sample data
- `app/api/chat.py`: chat endpoint that invokes the RAG agent

The API layer should not contain retrieval logic directly. It only validates requests, coordinates services, and returns response models.

### Core Layer

- `app/core/config.py`: environment configuration, path definitions, model settings
- `app/core/logging.py`: lightweight logger configuration

This layer centralizes configuration so model provider settings and local directories are not scattered throughout the codebase.

### RAG Layer

- `loader.py`: load documents from `data/docs/` and optional samples
- `splitter.py`: chunk source documents into retrieval-friendly segments
- `embeddings.py`: instantiate the embedding model wrapper
- `vectorstore.py`: create, persist, and reload the Chroma store
- `retriever.py`: configure retriever strategy and search parameters
- `agent.py`: define the tool-enabled agent using the retriever tool
- `chains.py`: prompts, citation formatting, and response shaping

### Frontend Layer

- `web/index.html`: layout with chat area, input form, source section, and ingest controls
- `web/style.css`: intentional but lightweight styling for desktop and mobile
- `web/app.js`: fetch API calls, render messages, refresh knowledge base, and show citations

## Data Sources and Ingestion

### Initial Knowledge Sources

The system should support both:

- Local project documents from `data/docs/`
- Built-in sample documents from `data/samples/`

The first version prioritizes local file ingestion, while also shipping sample data so the app can be demonstrated immediately.

### Supported File Types

- Required: `.md`, `.txt`
- Optional in first version: `.pdf`

PDF support should be implemented only if the dependency remains light and the flow stays reliable. If needed, the system can degrade gracefully by skipping unsupported files with clear reporting.

### Ingestion Flow

1. Scan target directories for supported files.
2. Load file contents into LangChain document objects.
3. Split documents into chunks with metadata containing source path and chunk identifiers.
4. Rebuild or update the Chroma index under `data/chroma/`.
5. Return an ingestion summary including indexed file count, chunk count, and any skipped files.

## Model Integration

### DeepSeek Chat Model

The chat model will use DeepSeek credentials from environment variables already configured in the system. The app should read these values through `config.py` and fail fast with a clear startup error if required variables are missing.

### Embeddings Strategy

Embeddings should be isolated behind `embeddings.py` so the implementation can be replaced without affecting the rest of the system.

Preferred approach:

- Use an OpenAI-compatible embeddings client when compatible credentials and model configuration are available.

Fallback approach:

- Keep the embedding configuration separate from the chat model settings so users can change embeddings later without restructuring the code.

The system should not hardcode a single provider assumption throughout the codebase.

## Agent Design

### Why an Agent Instead of Plain RetrievalQA

The project should expose a retrieval-backed intelligent Q&A flow rather than a simple chain wrapper. A tool-enabled agent provides a better foundation for future extension while remaining manageable in the first version.

### Initial Tool Set

Only one core tool is required in v1:

- `search_knowledge_base`

This tool queries the retriever and returns relevant passages plus metadata needed for citations.

### Agent Behavior Rules

The system prompt should constrain the agent to:

- Use retrieved evidence before answering
- State clearly when evidence is insufficient
- Never fabricate citations or claim unsupported facts
- Produce an answer plus source references

The first version should remain close to a focused retrieval agent, not a general-purpose autonomous agent.

## Request and Response Flow

### Ingest Endpoint

1. User places files under `data/docs/` or uses sample data.
2. Frontend calls the ingest endpoint.
3. Backend rebuilds the vector store.
4. Endpoint returns summary stats and any warnings.

### Chat Endpoint

1. User submits a question from the browser UI.
2. Backend checks that a usable knowledge base exists.
3. Agent invokes the retriever tool.
4. DeepSeek generates an answer grounded in retrieved chunks.
5. Backend returns structured output:
   - final answer
   - citation list
   - optional matched excerpts

### Frontend Rendering

The frontend should display:

- Chat history for the current page session
- An answer area
- A source list showing file names and supporting text snippets
- A control for rebuilding the knowledge base

## Error Handling

The system must fail clearly instead of masking missing dependencies or incomplete data.

### Required Behaviors

- If model configuration is missing, startup should fail with actionable messaging.
- If no vector index exists, `/chat` should return a message directing the user to ingest documents first.
- If some files fail during ingestion, the endpoint should still return partial success and list skipped files.
- If retrieval finds insufficient evidence, the answer should explicitly say that the available materials do not support a confident answer.
- Frontend network failures should show clear status messages rather than silent failure.

## Testing Strategy

Tests should cover the primary system path without depending on external API reliability for every assertion.

### Initial Test Set

- `test_health.py`: server health endpoint responds successfully
- `test_ingest.py`: sample or local docs can be indexed and produce summary metadata
- `test_chat.py`: chat endpoint returns the expected response shape when a knowledge base exists

### Testing Boundaries

- Keep external model calls minimal in tests
- Prefer validating structure, contract, and graceful failure paths
- Where model behavior is unavoidable, keep assertions broad and interface-focused

## User Experience

The web UI should stay simple but intentional:

- Clean chat layout
- Clear knowledge-base refresh action
- Citation panel that makes retrieval grounding visible
- Responsive layout for desktop and mobile

The page does not need a framework. Static assets are sufficient for the first version.

## Configuration

The repository should include:

- `.env.example` documenting required environment variables
- default local directories for docs and vector persistence
- README instructions for install, run, ingest, and chat

The implementation should rely on system environment variables at runtime, not commit real credentials.

## Delivery Scope

### Included in v1

- FastAPI backend
- Static web frontend
- Local document ingestion
- Sample document support
- Chroma persistence
- DeepSeek-backed agentic Q&A
- Citation display
- Basic automated tests
- Local run instructions

### Excluded from v1

- Login and auth
- Admin panel
- Long-term chat memory
- Complex tool orchestration
- Production deployment workflow

## Risks and Mitigations

### Embedding Provider Compatibility

Risk:
DeepSeek chat settings may be present while embedding configuration may differ.

Mitigation:
Abstract embeddings behind a dedicated module and document the configuration clearly.

### Empty or Low-Quality Knowledge Base

Risk:
Users may ask questions before indexing useful documents.

Mitigation:
Return explicit guidance and expose ingest status in the frontend.

### Overly Broad Agent Behavior

Risk:
A loosely constrained agent may hallucinate.

Mitigation:
Use a narrow tool set, strict prompt instructions, and require citations in the response contract.

## Implementation Guidance

The implementation phase should prioritize:

1. Clean project bootstrap
2. Config and paths
3. Ingestion pipeline
4. Chroma persistence
5. Chat agent path
6. Static web UI
7. Tests and README

The first version should optimize for a reliable local demo, not premature complexity.
