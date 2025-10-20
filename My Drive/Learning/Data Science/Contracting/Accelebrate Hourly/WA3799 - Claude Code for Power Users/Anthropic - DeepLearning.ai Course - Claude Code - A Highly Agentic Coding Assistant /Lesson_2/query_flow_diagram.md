### Query Flow Diagram

This diagram illustrates the complete flow of a user query through the RAG chatbot system.

---

## High-Level Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER BROWSER                             │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  User types: "What are numpy arrays?"                    │  │
│  │  [Send Button] ────────────────────────────────────────► │  │
│  └──────────────────────────────────────────────────────────┘  │
└────────────────────────────┬────────────────────────────────────┘
                             │ 1. POST /api/query
                             │    { query: "...", session_id: "..." }
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                      FASTAPI SERVER (app.py)                     │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  @app.post("/api/query")                                 │  │
│  │  1. Parse request                                        │  │
│  │  2. Create/retrieve session                              │  │
│  │  3. Call rag_system.query() ───────────────────────────► │  │
│  └──────────────────────────────────────────────────────────┘  │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                   RAG SYSTEM (rag_system.py)                     │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  1. Get conversation history from session_manager       │  │
│  │  2. Call ai_generator.generate_response()               │  │
│  │     - Pass query + history + tools                       │  │
│  │  3. Get sources from tool_manager                        │  │
│  │  4. Save exchange to session                             │  │
│  │  5. Return (answer, sources)                             │  │
│  └──────────────────────────────────────────────────────────┘  │
└───┬──────────────────────────────────────────────────────┬──────┘
    │                                                        │
    │ Get history                                            │ Save exchange
    ▼                                                        ▼
┌─────────────────────────┐                    ┌─────────────────────────┐
│  SESSION MANAGER        │                    │  SESSION MANAGER        │
│  (session_manager.py)   │                    │  (session_manager.py)   │
│  ┌────────────────────┐ │                    │  ┌────────────────────┐ │
│  │ Previous Q&A pairs │ │                    │  │ Store new Q&A pair │ │
│  │ User: ...          │ │                    │  │ for future context │ │
│  │ Assistant: ...     │ │                    │  └────────────────────┘ │
│  └────────────────────┘ │                    └─────────────────────────┘
└─────────────────────────┘

    Generate response with tools
    ▼
┌─────────────────────────────────────────────────────────────────┐
│                   AI GENERATOR (ai_generator.py)                 │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  1. Build system prompt + conversation history           │  │
│  │  2. Call Anthropic API with tools                        │  │
│  │  3. If Claude wants to use tools ──────────────────────► │  │
│  │  4. Execute tools via tool_manager                       │  │
│  │  5. Call API again with tool results                     │  │
│  │  6. Return final answer                                  │  │
│  └──────────────────────────────────────────────────────────┘  │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
                    ┌────────────────┐
                    │ Anthropic API  │
                    │ (Claude Sonnet)│
                    │                │
                    │ Decides to use │
                    │ search_course_ │
                    │ content tool   │
                    └────────┬───────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                   TOOL MANAGER (search_tools.py)                 │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  Tool: search_course_content                             │  │
│  │  Parameters from Claude:                                 │  │
│  │  - query: "numpy arrays"                                 │  │
│  │  - course_name: None                                     │  │
│  │  - lesson_number: None                                   │  │
│  │                                                           │  │
│  │  Execute search via vector_store ──────────────────────► │  │
│  └──────────────────────────────────────────────────────────┘  │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                    VECTOR STORE (vector_store.py)                │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  1. If course_name provided:                             │  │
│  │     - Resolve course name via semantic search            │  │
│  │     - Search course_catalog collection                   │  │
│  │  2. Build metadata filter (course + lesson)              │  │
│  │  3. Search course_content collection                     │  │
│  │     - Embed query: "numpy arrays"                        │  │
│  │     - Find top 5 similar chunks ───────────────────────► │  │
│  │  4. Return SearchResults                                 │  │
│  └──────────────────────────────────────────────────────────┘  │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
                    ┌────────────────┐
                    │   ChromaDB     │
                    │                │
                    │  Collections:  │
                    │  - course_     │
                    │    catalog     │
                    │  - course_     │
                    │    content     │
                    │                │
                    │  Embedding:    │
                    │  all-MiniLM-   │
                    │  L6-v2         │
                    └────────┬───────┘
                             │
                             │ Returns chunks with metadata
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                   Search Results Formatted                       │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  [Python for Data Science - Lesson 3]                    │  │
│  │  NumPy arrays are powerful data structures...            │  │
│  │                                                           │  │
│  │  [Python for Data Science - Lesson 4]                    │  │
│  │  Creating arrays with np.array()...                      │  │
│  │                                                           │  │
│  │  Sources stored: ["Python... - Lesson 3", "... 4"]      │  │
│  └──────────────────────────────────────────────────────────┘  │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             │ Tool result returned to Claude
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                      Anthropic API (Claude)                      │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  Claude receives search results as context              │  │
│  │  Synthesizes answer:                                     │  │
│  │                                                           │  │
│  │  "NumPy arrays are powerful, multi-dimensional data      │  │
│  │   structures in Python used for numerical computing.     │  │
│  │   They provide efficient storage and operations on       │  │
│  │   arrays of numbers. You can create them using           │  │
│  │   np.array()..."                                         │  │
│  └──────────────────────────────────────────────────────────┘  │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             │ Answer returned
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                   RAG SYSTEM (rag_system.py)                     │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  Collect:                                                │  │
│  │  - answer: "NumPy arrays are..."                         │  │
│  │  - sources: ["Python... - Lesson 3", "... - Lesson 4"]  │  │
│  │                                                           │  │
│  │  Return (answer, sources) to API endpoint                │  │
│  └──────────────────────────────────────────────────────────┘  │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                      FASTAPI SERVER (app.py)                     │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  Build QueryResponse:                                    │  │
│  │  {                                                        │  │
│  │    "answer": "NumPy arrays are...",                      │  │
│  │    "sources": ["Python... - Lesson 3", "... 4"],         │  │
│  │    "session_id": "session_1"                             │  │
│  │  }                                                        │  │
│  │                                                           │  │
│  │  Return JSON response                                    │  │
│  └──────────────────────────────────────────────────────────┘  │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             │ HTTP 200 OK + JSON payload
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                      USER BROWSER (script.js)                    │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  1. Remove loading spinner                               │  │
│  │  2. Parse markdown in answer                             │  │
│  │  3. Display answer in chat                               │  │
│  │  4. Add collapsible sources section                      │  │
│  │  5. Scroll to bottom                                     │  │
│  │  6. Re-enable input                                      │  │
│  └──────────────────────────────────────────────────────────┘  │
│                                                                  │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  💬 User                                                 │  │
│  │  What are numpy arrays?                                  │  │
│  │                                                           │  │
│  │  🤖 Assistant                                            │  │
│  │  NumPy arrays are powerful, multi-dimensional data       │  │
│  │  structures in Python used for numerical computing...    │  │
│  │                                                           │  │
│  │  📚 Sources ▼                                            │  │
│  │     Python for Data Science - Lesson 3,                  │  │
│  │     Python for Data Science - Lesson 4                   │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

---

## Detailed Component Interaction Diagram

```
┌───────────────────────────────────────────────────────────────────────────┐
│                         QUERY PROCESSING PIPELINE                          │
└───────────────────────────────────────────────────────────────────────────┘

PHASE 1: REQUEST INITIATION
────────────────────────────

Frontend (script.js)                   Backend (app.py)
     │                                      │
     │ sendMessage()                        │
     │  - Validate input                    │
     │  - Show loading                      │
     │  - Disable UI                        │
     │                                      │
     ├──── POST /api/query ───────────────►│ query_documents()
     │     {                                │  - Validate with Pydantic
     │       query: "...",                  │  - Extract session_id
     │       session_id: "..."              │
     │     }                                │
     │                                      │
     │                                      ├─ Create/Get Session
     │                                      │
     │                                      ├─ Call RAG System
     │                                      │
     │                                      ▼


PHASE 2: RAG ORCHESTRATION
───────────────────────────

                    RAGSystem (rag_system.py)
                            │
                            │ query()
                            │
        ┌───────────────────┼───────────────────┐
        │                   │                   │
        ▼                   ▼                   ▼
SessionManager        AIGenerator        ToolManager
        │                   │                   │
        │                   │                   │
get_conversation_    generate_response()   get_tool_
history()                  │               definitions()
        │                   │                   │
        │◄──────────────────┤                   │
        │    Pass history    │                   │
        │                   │◄──────────────────┤
        │                   │    Pass tools      │
        │                   │                   │
        │                   ▼                   │
        │                                       │
        │          Anthropic API Call           │
        │          (with tools)                 │
        │                   │                   │
        │                   ▼                   │
        │                                       │
        │          Tool Use Detected            │
        │                   │                   │
        │                   ├──►execute_tool()──┤
        │                   │                   │
        │                   │                   ▼


PHASE 3: TOOL EXECUTION (Search)
─────────────────────────────────

                        ToolManager
                             │
                             │ execute_tool("search_course_content")
                             │
                             ▼
                    CourseSearchTool
                             │
                             │ execute(query, course_name, lesson_number)
                             │
                             ▼
                      VectorStore
                             │
                ┌────────────┼────────────┐
                │            │            │
                ▼            ▼            ▼
        1. Resolve    2. Build     3. Search
        course name   filter       content
                │            │            │
                ▼            │            │
        Query course_        │            │
        catalog w/           │            │
        semantic match       │            │
                │            │            │
                └────────────┴────────────┘
                             │
                             ▼
                        ChromaDB
                        query()
                             │
                ┌────────────┼────────────┐
                │            │            │
                ▼            ▼            ▼
          Embed query   Vector       Filter by
          text using    search       metadata
          sentence-     in           (course,
          transformers  collection   lesson)
                │            │            │
                └────────────┴────────────┘
                             │
                             ▼
                  Return top N chunks
                  with metadata
                             │
                             ▼
                    Format results:
                    [Course - Lesson]
                    content...
                             │
                             ▼
                    Store sources for UI
                             │
                             ▼
                    Return to AI Generator


PHASE 4: AI SYNTHESIS
──────────────────────

                      AIGenerator
                           │
                           │ _handle_tool_execution()
                           │
                           ├─ Add tool results to messages
                           │
                           ├─ Call Anthropic API again
                           │  (WITHOUT tools this time)
                           │
                           ▼
                    Claude receives:
                    1. Original query
                    2. Search results as context
                           │
                           │
                           ▼
                    Claude synthesizes answer
                    from search results
                           │
                           ▼
                    Return final text
                           │
                           ▼


PHASE 5: RESPONSE ASSEMBLY
───────────────────────────

                     RAGSystem
                          │
                          │ query() continues
                          │
         ┌────────────────┼────────────────┐
         │                │                │
         ▼                ▼                ▼
    Get answer      Get sources      Update session
    from AI         from tool         with Q&A pair
    generator       manager
         │                │                │
         └────────────────┴────────────────┘
                          │
                          ▼
              return (answer, sources)
                          │
                          ▼


PHASE 6: HTTP RESPONSE
───────────────────────

                   FastAPI (app.py)
                          │
                          │ query_documents() receives
                          │ (answer, sources)
                          │
                          ├─ Build QueryResponse
                          │  {
                          │    answer: "...",
                          │    sources: [...],
                          │    session_id: "..."
                          │  }
                          │
                          ├─ Serialize to JSON
                          │
                          ▼
                  HTTP 200 OK
                  Content-Type: application/json
                          │
                          ▼


PHASE 7: FRONTEND RENDERING
────────────────────────────

              Frontend (script.js)
                     │
                     │ fetch() promise resolves
                     │
                     ├─ response.json()
                     │
                     ├─ Store session_id
                     │
                     ├─ Remove loading spinner
                     │
                     ├─ addMessage()
                     │   │
                     │   ├─ Parse markdown → HTML
                     │   │  (using marked.js)
                     │   │
                     │   ├─ Create message div
                     │   │
                     │   ├─ Add sources collapsible
                     │   │
                     │   └─ Append to chat
                     │
                     ├─ Scroll to bottom
                     │
                     └─ Re-enable input
                          │
                          ▼
                    Ready for next query!
```

---

## Data Flow Summary

```
┌─────────┐
│  Query  │ "What are numpy arrays?"
└────┬────┘
     │
     ▼
┌─────────────────┐
│  Session Data   │ Previous conversation context
└────┬────────────┘
     │
     ▼
┌─────────────────┐
│  AI Decision    │ "I need to search for course content"
└────┬────────────┘
     │
     ▼
┌─────────────────┐
│  Tool Call      │ search_course_content(query="numpy arrays")
└────┬────────────┘
     │
     ▼
┌─────────────────┐
│ Vector Search   │ Embed query → Find similar chunks
└────┬────────────┘
     │
     ▼
┌─────────────────┐
│ Search Results  │ [Course X - Lesson Y] content...
└────┬────────────┘
     │
     ▼
┌─────────────────┐
│ AI Synthesis    │ Generate natural language answer
└────┬────────────┘
     │
     ▼
┌─────────────────┐
│ Response + Meta │ {answer, sources, session_id}
└────┬────────────┘
     │
     ▼
┌─────────────────┐
│  User Display   │ Rendered in chat UI with sources
└─────────────────┘
```

---

## Tool Execution Loop (Detailed)

```
┌──────────────────────────────────────────────────────────┐
│  TOOL EXECUTION LOOP                                     │
│  (When Claude decides to use search_course_content)     │
└──────────────────────────────────────────────────────────┘

     ┌─────────────────────────────────────────┐
     │   1. Initial API Call                    │
     │   ─────────────────────────────────────  │
     │   Messages: [                            │
     │     {role: "user", content: "query"}     │
     │   ]                                      │
     │   Tools: [search_course_content, ...]    │
     └──────────────┬──────────────────────────┘
                    │
                    ▼
     ┌─────────────────────────────────────────┐
     │   2. Claude Response                     │
     │   ─────────────────────────────────────  │
     │   stop_reason: "tool_use"                │
     │   content: [                             │
     │     {                                    │
     │       type: "tool_use",                  │
     │       name: "search_course_content",     │
     │       input: {                           │
     │         query: "numpy arrays",           │
     │         course_name: null,               │
     │         lesson_number: null              │
     │       }                                  │
     │     }                                    │
     │   ]                                      │
     └──────────────┬──────────────────────────┘
                    │
                    ▼
     ┌─────────────────────────────────────────┐
     │   3. Tool Execution                      │
     │   ─────────────────────────────────────  │
     │   tool_manager.execute_tool(             │
     │     "search_course_content",             │
     │     query="numpy arrays",                │
     │     course_name=null,                    │
     │     lesson_number=null                   │
     │   )                                      │
     │   ↓                                      │
     │   vector_store.search(...)               │
     │   ↓                                      │
     │   Returns formatted results              │
     └──────────────┬──────────────────────────┘
                    │
                    ▼
     ┌─────────────────────────────────────────┐
     │   4. Build Tool Result Message           │
     │   ─────────────────────────────────────  │
     │   Messages: [                            │
     │     {role: "user", content: "query"},    │
     │     {role: "assistant",                  │
     │      content: [tool_use block]},         │
     │     {role: "user",                       │
     │      content: [                          │
     │        {                                 │
     │          type: "tool_result",            │
     │          tool_use_id: "...",             │
     │          content: "[Course X]..."        │
     │        }                                 │
     │      ]}                                  │
     │   ]                                      │
     └──────────────┬──────────────────────────┘
                    │
                    ▼
     ┌─────────────────────────────────────────┐
     │   5. Final API Call                      │
     │   ─────────────────────────────────────  │
     │   Messages: [full conversation above]    │
     │   Tools: NOT included this time          │
     └──────────────┬──────────────────────────┘
                    │
                    ▼
     ┌─────────────────────────────────────────┐
     │   6. Claude Final Response               │
     │   ─────────────────────────────────────  │
     │   stop_reason: "end_turn"                │
     │   content: [                             │
     │     {                                    │
     │       type: "text",                      │
     │       text: "NumPy arrays are..."        │
     │     }                                    │
     │   ]                                      │
     └─────────────────────────────────────────┘
```

---

## Timing & Performance

```
Total Request Time: ~2-4 seconds (typical)

┌─────────────────────────────────────────┐
│  Time Breakdown                         │
├─────────────────────────────────────────┤
│  Frontend → Backend:        ~50ms       │
│  Session retrieval:         ~5ms        │
│  Initial Claude API call:   ~800ms      │
│  Tool execution:            ~100ms      │
│    - Course resolution:     ~30ms       │
│    - Vector search:         ~50ms       │
│    - Result formatting:     ~20ms       │
│  Final Claude API call:     ~1200ms     │
│  Response serialization:    ~10ms       │
│  Backend → Frontend:        ~50ms       │
│  Frontend rendering:        ~20ms       │
├─────────────────────────────────────────┤
│  TOTAL:                     ~2.2s       │
└─────────────────────────────────────────┘

Optimization Points:
• ChromaDB uses persistent storage (no re-embedding)
• Embedding model loaded once and cached
• API parameters pre-built where possible
• Session history limited to prevent token overflow
```

---

## Error Handling Flow

```
┌──────────────┐
│  User Query  │
└──────┬───────┘
       │
       ▼
   Try/Catch at each layer:
       │
       ├─► Frontend (script.js)
       │   └─► Shows error message in chat
       │       Re-enables input
       │
       ├─► FastAPI (app.py)
       │   └─► Returns HTTPException
       │       Status 500 + error detail
       │
       ├─► RAG System (rag_system.py)
       │   └─► Logs error
       │       Returns empty results
       │
       ├─► Vector Store (vector_store.py)
       │   └─► Returns SearchResults.empty()
       │       With error message
       │
       └─► Tool Execution (search_tools.py)
           └─► Returns error string
               Claude sees error and responds appropriately
```
