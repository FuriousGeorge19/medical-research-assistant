### Query Flow Trace: Frontend to Backend

This document traces the complete journey of a user query through the RAG chatbot system, from user input in the browser to the final AI-generated response.

---

## Overview

```
User Input (Browser)
    ↓
Frontend JavaScript (script.js)
    ↓ HTTP POST /api/query
FastAPI Endpoint (app.py)
    ↓
RAG System (rag_system.py)
    ↓
AI Generator (ai_generator.py) ← → Tool Manager (search_tools.py)
    ↓                                      ↓
Session Manager                      Vector Store (vector_store.py)
(session_manager.py)                       ↓
    ↓                                  ChromaDB Search
Response ← ← ← ← ← ← ← ← ← ← ← ← ← ← ← ←
```

---

## Detailed Step-by-Step Flow

### Phase 1: Frontend - User Input

**File**: `frontend/script.js`

#### Step 1: User Enters Query (Line 45)
```javascript
async function sendMessage() {
    const query = chatInput.value.trim();
```
- User types question and clicks send or presses Enter
- Input is trimmed of whitespace

#### Step 2: UI Updates (Lines 50-60)
```javascript
chatInput.value = '';
chatInput.disabled = true;
sendButton.disabled = true;
addMessage(query, 'user');  // Show user's message
const loadingMessage = createLoadingMessage();  // Show loading animation
```
- Input cleared and disabled
- User message displayed in chat
- Loading spinner added

#### Step 3: API Request (Lines 63-72)
```javascript
const response = await fetch(`${API_URL}/query`, {
    method: 'POST',
    headers: {
        'Content-Type': 'application/json',
    },
    body: JSON.stringify({
        query: query,
        session_id: currentSessionId
    })
});
```
- HTTP POST to `/api/query`
- Payload: `{ query: "user's question", session_id: "session_1" }`
- Session ID tracks conversation history (null for first query)

---

### Phase 2: Backend - API Endpoint

**File**: `backend/app.py`

#### Step 4: FastAPI Receives Request (Line 56)
```python
@app.post("/api/query", response_model=QueryResponse)
async def query_documents(request: QueryRequest):
```
- FastAPI parses JSON body into `QueryRequest` object
- Pydantic validates: `query` (required), `session_id` (optional)

#### Step 5: Session Management (Lines 61-63)
```python
session_id = request.session_id
if not session_id:
    session_id = rag_system.session_manager.create_session()
```
- Creates new session if first query
- Existing session continues conversation thread

#### Step 6: Delegate to RAG System (Line 66)
```python
answer, sources = rag_system.query(request.query, session_id)
```
- Hands off to RAG orchestrator
- Receives back answer text + source list

---

### Phase 3: RAG System - Orchestration

**File**: `backend/rag_system.py`

#### Step 7: RAG Query Processing (Line 102)
```python
def query(self, query: str, session_id: Optional[str] = None) -> Tuple[str, List[str]]:
```
- Central orchestrator for all RAG components

#### Step 8: Retrieve Conversation History (Lines 117-119)
```python
history = None
if session_id:
    history = self.session_manager.get_conversation_history(session_id)
```
- Fetches previous Q&A exchanges for context
- Returns formatted string like:
  ```
  User: What is Python?
  Assistant: Python is a programming language...
  User: How do I install it?
  ```

#### Step 9: Generate AI Response (Lines 122-127)
```python
response = self.ai_generator.generate_response(
    query=prompt,
    conversation_history=history,
    tools=self.tool_manager.get_tool_definitions(),
    tool_manager=self.tool_manager
)
```
- Passes query, history, and available tools to AI
- Tool definitions include search capabilities

#### Step 10: Extract Sources (Lines 129-133)
```python
sources = self.tool_manager.get_last_sources()
self.tool_manager.reset_sources()
```
- Retrieves sources from any tool calls made during generation
- Clears sources for next query

#### Step 11: Update History (Lines 136-137)
```python
if session_id:
    self.session_manager.add_exchange(session_id, query, response)
```
- Saves Q&A pair for future context

---

### Phase 4: AI Generation with Tools

**File**: `backend/ai_generator.py`

#### Step 12: Build System Prompt (Lines 61-65)
```python
system_content = (
    f"{self.SYSTEM_PROMPT}\n\nPrevious conversation:\n{conversation_history}"
    if conversation_history
    else self.SYSTEM_PROMPT
)
```
- Combines static system instructions with conversation history
- System prompt defines search tool usage rules (lines 8-30)

#### Step 13: Prepare API Call (Lines 68-77)
```python
api_params = {
    **self.base_params,  # model, temperature, max_tokens
    "messages": [{"role": "user", "content": query}],
    "system": system_content
}
if tools:
    api_params["tools"] = tools
    api_params["tool_choice"] = {"type": "auto"}
```
- Builds parameters for Anthropic API
- Includes tool definitions for Claude to use

#### Step 14: Call Claude API (Line 80)
```python
response = self.client.messages.create(**api_params)
```
- Sends request to Anthropic
- Claude decides whether to use search tool or answer directly

#### Step 15: Handle Tool Use (Lines 83-84)
```python
if response.stop_reason == "tool_use" and tool_manager:
    return self._handle_tool_execution(response, api_params, tool_manager)
```
- If Claude wants to search, execute tools
- Otherwise return direct answer (line 87)

---

### Phase 5: Tool Execution (When Claude Needs to Search)

**Files**: `backend/ai_generator.py`, `backend/search_tools.py`, `backend/vector_store.py`

#### Step 16: Extract Tool Calls (Lines 104-120 in ai_generator.py)
```python
for content_block in initial_response.content:
    if content_block.type == "tool_use":
        tool_result = tool_manager.execute_tool(
            content_block.name,  # "search_course_content"
            **content_block.input  # {query: "...", course_name: "...", lesson_number: ...}
        )
```
- Claude returns tool use blocks with parameters
- Example: `{name: "search_course_content", input: {query: "numpy arrays", course_name: "Python"}}`

#### Step 17: Execute Search Tool (Line 52 in search_tools.py)
```python
def execute(self, query: str, course_name: Optional[str] = None,
            lesson_number: Optional[int] = None) -> str:
```
- Receives search parameters from Claude
- Delegates to vector store

#### Step 18: Vector Store Search (Line 61 in vector_store.py)
```python
def search(self, query: str, course_name: Optional[str] = None,
           lesson_number: Optional[int] = None, limit: Optional[int] = None) -> SearchResults:
```

**Step 18a: Resolve Course Name** (Lines 79-83)
```python
course_title = None
if course_name:
    course_title = self._resolve_course_name(course_name)
    if not course_title:
        return SearchResults.empty(f"No course found matching '{course_name}'")
```
- Uses vector search on course catalog to find matching course
- Handles partial matches (e.g., "Python" matches "Python Basics")

**Step 18b: Build Filter** (Line 86)
```python
filter_dict = self._build_filter(course_title, lesson_number)
```
- Creates ChromaDB filter for course and/or lesson
- Example: `{"$and": [{"course_title": "Python Basics"}, {"lesson_number": 2}]}`

**Step 18c: Semantic Search** (Lines 92-98)
```python
results = self.course_content.query(
    query_texts=[query],
    n_results=search_limit,
    where=filter_dict
)
return SearchResults.from_chroma(results)
```
- ChromaDB performs semantic vector search
- Returns most relevant chunks with metadata
- Uses sentence-transformer embeddings (`all-MiniLM-L6-v2`)

#### Step 19: Format Search Results (Line 88 in search_tools.py)
```python
return self._format_results(results)
```
- Formats as: `[Course Title - Lesson X]\ncontent\n\n[Course Title - Lesson Y]\ncontent`
- Stores sources internally: `["Python Basics - Lesson 2", "Python Basics - Lesson 3"]`

#### Step 20: Return Results to Claude (Lines 116-124 in ai_generator.py)
```python
tool_results.append({
    "type": "tool_result",
    "tool_use_id": content_block.id,
    "content": tool_result  # Formatted search results
})
messages.append({"role": "user", "content": tool_results})
```
- Packages tool results as new user message
- Claude receives search results as context

#### Step 21: Final Response from Claude (Lines 127-135 in ai_generator.py)
```python
final_params = {
    **self.base_params,
    "messages": messages,  # Original query + tool results
    "system": base_params["system"]
}
final_response = self.client.messages.create(**final_params)
return final_response.content[0].text
```
- Claude synthesizes answer from search results
- Returns natural language response with information from chunks

---

### Phase 6: Response Path Back to Frontend

**File**: `backend/app.py`

#### Step 22: Build Response (Lines 68-72)
```python
return QueryResponse(
    answer=answer,
    sources=sources,
    session_id=session_id
)
```
- Packages answer, sources, and session ID
- FastAPI serializes to JSON

---

### Phase 7: Frontend - Display Response

**File**: `frontend/script.js`

#### Step 23: Receive Response (Lines 76-85)
```javascript
const data = await response.json();

if (!currentSessionId) {
    currentSessionId = data.session_id;
}

loadingMessage.remove();
addMessage(data.answer, 'assistant', data.sources);
```
- Parses JSON response
- Stores session ID for future queries
- Removes loading spinner
- Displays assistant message

#### Step 24: Render Message (Lines 113-138)
```javascript
function addMessage(content, type, sources = null, isWelcome = false) {
    const displayContent = type === 'assistant' ? marked.parse(content) : escapeHtml(content);

    let html = `<div class="message-content">${displayContent}</div>`;

    if (sources && sources.length > 0) {
        html += `
            <details class="sources-collapsible">
                <summary class="sources-header">Sources</summary>
                <div class="sources-content">${sources.join(', ')}</div>
            </details>
        `;
    }
}
```
- Converts markdown to HTML (uses marked.js)
- Adds collapsible sources section if available
- Scrolls to bottom of chat

---

## Complete Example Flow

### User Query: "What are numpy arrays?"

1. **Frontend**: User types and sends query
   - POST `/api/query` with `{query: "What are numpy arrays?", session_id: "session_1"}`

2. **API Endpoint**: Receives request, creates/retrieves session
   - Calls `rag_system.query("What are numpy arrays?", "session_1")`

3. **RAG System**: Orchestrates processing
   - Retrieves conversation history (if any)
   - Calls AI generator with query + tools

4. **AI Generator**: Calls Claude with search tool
   - Claude decides to use `search_course_content` tool
   - Tool call: `{query: "numpy arrays", course_name: null, lesson_number: null}`

5. **Search Tool**: Executes search
   - Calls `vector_store.search("numpy arrays")`

6. **Vector Store**: Performs semantic search
   - Searches ChromaDB with embedding of "numpy arrays"
   - Returns 5 most relevant chunks from course content
   - Example results:
     ```
     [Python for Data Science - Lesson 3]
     NumPy arrays are powerful data structures...

     [Python for Data Science - Lesson 4]
     Creating arrays with np.array()...
     ```

7. **Search Tool**: Formats results and stores sources
   - Formats for Claude consumption
   - Stores: `["Python for Data Science - Lesson 3", "Python for Data Science - Lesson 4"]`

8. **AI Generator**: Sends results back to Claude
   - Claude receives search results as context
   - Claude generates: "NumPy arrays are powerful, multi-dimensional data structures in Python..."

9. **RAG System**: Collects response and sources
   - Gets answer from AI generator
   - Gets sources from tool manager: `["Python for Data Science - Lesson 3", ...]`
   - Saves exchange to session history

10. **API Endpoint**: Returns JSON response
    ```json
    {
      "answer": "NumPy arrays are powerful, multi-dimensional...",
      "sources": ["Python for Data Science - Lesson 3", "Python for Data Science - Lesson 4"],
      "session_id": "session_1"
    }
    ```

11. **Frontend**: Displays response
    - Renders markdown-formatted answer
    - Shows collapsible sources section
    - Stores session ID for next query

---

## Key Design Patterns

### 1. Tool-Based Retrieval
- Claude decides when and how to search
- More flexible than direct vector search
- Can handle multi-step reasoning

### 2. Session-Aware Conversations
- Session manager maintains context across queries
- Enables follow-up questions
- History limit prevents context overflow

### 3. Semantic Search with Filters
- Vector embeddings capture meaning, not just keywords
- Metadata filters (course, lesson) narrow results
- Fuzzy course name matching improves UX

### 4. Separation of Concerns
- Each component has single responsibility
- Clean interfaces between layers
- Easy to test and modify independently

### 5. Source Attribution
- Tool tracks sources during execution
- Displayed to user for transparency
- Enables fact-checking and deeper exploration

---

## Performance Considerations

1. **ChromaDB Persistence**: Vector store persists to disk, avoiding re-embedding on startup
2. **Embedding Caching**: Sentence-transformer model loaded once, reused for all queries
3. **History Limits**: Session manager caps history to prevent token overflow
4. **Batch Processing**: Documents chunked and embedded in batches during ingestion
5. **Static Parameters**: AI generator pre-builds base API parameters to avoid reconstruction

---

## Code References

| Component | File | Key Functions |
|-----------|------|---------------|
| Frontend | `frontend/script.js` | `sendMessage()` (line 45), `addMessage()` (line 113) |
| API Endpoint | `backend/app.py` | `query_documents()` (line 56) |
| RAG System | `backend/rag_system.py` | `query()` (line 102) |
| AI Generator | `backend/ai_generator.py` | `generate_response()` (line 43), `_handle_tool_execution()` (line 89) |
| Search Tool | `backend/search_tools.py` | `execute()` (line 52), `_format_results()` (line 88) |
| Vector Store | `backend/vector_store.py` | `search()` (line 61), `_resolve_course_name()` (line 102) |
| Session Manager | `backend/session_manager.py` | `get_conversation_history()` (line 42), `add_exchange()` (line 37) |
