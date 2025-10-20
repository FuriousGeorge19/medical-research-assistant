# Codebase Overview

This is a **RAG (Retrieval-Augmented Generation) chatbot system** for querying course materials. It combines semantic search with Anthropic's Claude AI to provide intelligent, context-aware answers from course documentation.

## Structure

The project has three main directories:

### backend/ - Python FastAPI application
- `app.py` - FastAPI server with REST API endpoints
- `rag_system.py` - Main RAG orchestrator
- `document_processor.py` - Document parsing and chunking
- `vector_store.py` - ChromaDB vector database wrapper
- `ai_generator.py` - Anthropic Claude API integration
- `session_manager.py` - Conversation history management
- `search_tools.py` - Tool definitions for Claude

### frontend/ - Web interface
- `index.html` - Chat UI
- `script.js` - Frontend logic and API communication
- `style.css` - Styling

### docs/ - Sample course materials (4 text files)

## Architecture

```
Frontend (Web UI)
    ↓ HTTP REST API
Backend (FastAPI)
    ↓ Orchestration
RAG System → Vector Store (ChromaDB) + AI Generator (Claude) + Session Manager
    ↓
Course Documents
```

## Tech Stack

- **Backend**: Python 3.13+, FastAPI
- **AI**: Anthropic Claude with tool calling
- **Search**: ChromaDB + sentence-transformers embeddings
- **Frontend**: HTML/CSS/JavaScript

## Key Flow

1. User asks a question → Frontend sends to `/api/query`
2. System searches vector store for relevant course content
3. Claude uses search tools to retrieve context
4. Claude generates answer with source attribution
5. Response rendered in chat UI

## Detailed Architecture

### Architecture Pattern: Full-Stack Web Application with RAG Pipeline

```
┌─────────────────────────────────────────────────────────┐
│              Frontend (Web Browser)                      │
│  ┌──────────────────────────────────────────────────┐  │
│  │ index.html / script.js / style.css              │  │
│  │ - Chat UI                                       │  │
│  │ - Session management                           │  │
│  │ - Real-time message display                    │  │
│  └──────────────────────────────────────────────────┘  │
└────────────────┬──────────────────────────────────────┘
                 │ HTTP REST API
                 ↓
┌─────────────────────────────────────────────────────────┐
│          Backend (FastAPI Server)                       │
│  ┌──────────────────────────────────────────────────┐  │
│  │ FastAPI Application (app.py)                    │  │
│  │ ├─ /api/query (POST) → Process questions       │  │
│  │ └─ /api/courses (GET) → Course statistics      │  │
│  └──────────────────────────────────────────────────┘  │
│              ↓ Orchestration                            │
│  ┌──────────────────────────────────────────────────┐  │
│  │      RAG System (rag_system.py)                 │  │
│  │  - Coordinates all RAG components              │  │
│  │  - Manages document ingestion                  │  │
│  │  - Routes queries through pipeline             │  │
│  └──────────────────────────────────────────────────┘  │
└────┬────────────┬─────────────────────┬────────────────┘
     ↓            ↓                     ↓
┌──────────────┐ ┌─────────────────┐ ┌──────────────────┐
│SessionManager│ │Vector Store     │ │AI Generator      │
│              │ │ (ChromaDB)       │ │ (Anthropic API)  │
│- Sessions    │ │ - Embeddings    │ │ - Claude Sonnet  │
│- Conversation│ │ - Semantic      │ │ - Tool calling   │
│  History     │ │   Search        │ │ - Prompt         │
│              │ │ - Metadata      │ │   orchestration  │
└──────────────┘ └─────────────────┘ └──────────────────┘
                      ↑
        ┌─────────────┴─────────────┐
        ↓                           ↓
┌──────────────────┐      ┌─────────────────────┐
│Document Processor│      │Search Tools (Claude)│
│                  │      │                     │
│- Parse documents │      │- Course search tool │
│- Chunking        │      │- Smart filtering    │
│- Metadata extract│      │- Tool integration   │
└──────────────────┘      └─────────────────────┘
        ↑
┌───────────────┐
│  Course Docs  │
│ (.txt files)  │
└───────────────┘
```

## Key Files and Their Roles

| File | Purpose |
|------|---------|
| **app.py** | FastAPI server with REST API endpoints (`/api/query`, `/api/courses`), CORS configuration, static file serving, startup document loading |
| **config.py** | Centralized configuration (API keys, model names, chunk sizes, database paths) loaded from `.env` |
| **models.py** | Pydantic data models: `Course`, `Lesson`, `CourseChunk` for type safety |
| **rag_system.py** | Main orchestrator coordinating all RAG components; handles document ingestion and query processing |
| **document_processor.py** | Parses course documents, performs intelligent sentence-based text chunking with overlap |
| **vector_store.py** | ChromaDB wrapper managing vector embeddings, document storage, and semantic search |
| **ai_generator.py** | Wrapper around Anthropic's Claude API with system prompts and tool integration |
| **session_manager.py** | Manages conversation sessions and message history with configurable history limits |
| **search_tools.py** | Defines Claude tools for semantic search with course/lesson filtering |
| **index.html** | Modern web UI with chat interface, course statistics sidebar, suggested questions |
| **script.js** | Frontend logic: session management, API communication, message rendering, markdown support |
| **run.sh** | Deployment script that starts the FastAPI server on port 8000 |

## Data Flow for Query Processing

1. **User Input** → Frontend sends query via `/api/query` endpoint
2. **Session Management** → Creates/maintains session and conversation history
3. **RAG System** → Orchestrates the retrieval and generation:
   - Searches vector store for semantically similar content
   - Passes relevant documents as context to Claude
4. **Claude Tool Calling** → AI uses `search_course_content` tool to retrieve relevant material
5. **Response Generation** → Claude synthesizes answer from context
6. **Response Return** → Answer + source attribution sent back to frontend
7. **Display** → Frontend renders markdown-formatted response with sources

## Key Integration Points

- **ChromaDB**: Persistent vector storage with sentence-transformer embeddings
- **Sentence-Transformers**: Semantic embedding model (`all-MiniLM-L6-v2`)
- **Anthropic Claude**: LLM with tool use capability (`claude-sonnet-4-20250514`)
- **FastAPI**: REST API framework with CORS and static file serving
- **Python-dotenv**: Secure environment variable management

## Design Principles

1. **Separation of Concerns**: Each module has a single responsibility (document processing, vector storage, AI generation, etc.)
2. **Tool-Based Architecture**: Claude uses defined tools for controlled search behavior
3. **Session-Aware**: Maintains conversation context for multi-turn interactions
4. **Semantic Search**: Uses embeddings for intelligent content matching beyond keyword search
5. **Source Attribution**: Returns document sources with answers for transparency

This is a production-ready RAG system suitable for educational platforms, knowledge bases, or internal documentation systems that require intelligent question-answering capabilities.
