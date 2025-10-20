### Running the RAG Chatbot Application

This guide will walk you through setting up and running the Course Materials RAG System.

---

## Prerequisites

Before you start, ensure you have:

- **Python 3.13+** installed
- **uv** (Python package manager) - [Installation Guide](https://docs.astral.sh/uv/)
- **Anthropic API Key** - [Get one here](https://console.anthropic.com/)
- **Git Bash** (Windows users) - [Download here](https://git-scm.com/downloads/win)

---

## Step-by-Step Setup

### 1. Navigate to Project Directory

```bash
cd "starting-ragchatbot-codebase"
```

### 2. Install uv (if not already installed)

**macOS/Linux:**
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

**Windows (PowerShell):**
```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

**Verify installation:**
```bash
uv --version
```

### 3. Install Python Dependencies

```bash
uv sync
```

This will install all required packages:
- `chromadb==1.0.15` - Vector database
- `anthropic==0.58.2` - Claude API client
- `sentence-transformers==5.0.0` - Embedding model
- `fastapi==0.116.1` - Web framework
- `uvicorn==0.35.0` - ASGI server
- `python-multipart==0.0.20` - Form data parsing
- `python-dotenv==1.1.1` - Environment variable management

### 4. Configure Environment Variables

**Create `.env` file in the root directory:**

```bash
# Copy from example
cp .env.example .env
```

**Edit `.env` and add your API key:**
```bash
ANTHROPIC_API_KEY=sk-ant-api03-your-actual-key-here
```

**Configuration Details** (from `backend/config.py`):
```python
# Default settings (you can modify in config.py if needed):
ANTHROPIC_MODEL = "claude-sonnet-4-20250514"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"
CHUNK_SIZE = 800
CHUNK_OVERLAP = 100
MAX_RESULTS = 5
MAX_HISTORY = 2
CHROMA_PATH = "./chroma_db"
```

---

## Running the Application

### Option 1: Quick Start with Script (Recommended)

```bash
# Make script executable (first time only)
chmod +x run.sh

# Run the application
./run.sh
```

**What the script does:**
- Creates necessary directories (`docs/`)
- Checks if `backend/` directory exists
- Changes to backend directory
- Starts uvicorn server on port 8000 with auto-reload

### Option 2: Manual Start

```bash
cd backend
uv run uvicorn app:app --reload --port 8000
```

**Command breakdown:**
- `uv run` - Runs command in uv-managed environment
- `uvicorn` - ASGI server
- `app:app` - Module:application instance
- `--reload` - Auto-restart on code changes (development mode)
- `--port 8000` - Listen on port 8000

---

## Accessing the Application

Once started, you'll see output like:
```
Starting Course Materials RAG System...
Make sure you have set your ANTHROPIC_API_KEY in .env
INFO:     Will watch for changes in these directories: ['/path/to/backend']
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Started reloader process [12345] using StatReload
INFO:     Started server process [12346]
INFO:     Waiting for application startup.
Loading initial documents...
Loaded 4 courses with 127 chunks
INFO:     Application startup complete.
```

**Access points:**

1. **Web Interface** (Main UI)
   - URL: `http://localhost:8000`
   - Interactive chat interface
   - Course statistics sidebar
   - Suggested questions

2. **API Documentation** (Swagger UI)
   - URL: `http://localhost:8000/docs`
   - Interactive API testing
   - Endpoint documentation

3. **Alternative API Docs** (ReDoc)
   - URL: `http://localhost:8000/redoc`
   - Alternative documentation format

---

## What Happens on Startup

**Automatic Document Loading** (`app.py:88-98`):

1. Checks for `../docs` directory
2. Loads all course documents (`.txt`, `.pdf`, `.docx` files)
3. Processes and chunks documents
4. Stores embeddings in ChromaDB
5. Reports count: "Loaded X courses with Y chunks"

**Sample output:**
```
Loading initial documents...
Added new course: Introduction to Python (28 chunks)
Added new course: Advanced Python (35 chunks)
Added new course: Data Science Basics (32 chunks)
Added new course: Machine Learning 101 (32 chunks)
Loaded 4 courses with 127 chunks
```

---

## Adding Course Documents

To add your own course materials:

1. **Place files in `docs/` directory**
   ```bash
   docs/
   ├── course1_script.txt
   ├── course2_script.txt
   └── your_new_course.txt
   ```

2. **Expected format:**
   ```
   Course Title: Your Course Name
   Course Link: https://example.com/course
   Course Instructor: Instructor Name

   Lesson 0: Introduction
   Lesson Link: https://example.com/lesson-0
   Lesson content goes here...

   Lesson 1: Getting Started
   Content for lesson 1...
   ```

3. **Restart the server** to load new documents
   - Press `Ctrl+C` to stop
   - Run `./run.sh` again

4. **Or reload dynamically** via API (if implemented)

---

## Troubleshooting

### Issue: "ANTHROPIC_API_KEY not set"

**Solution:**
- Ensure `.env` file exists in root directory
- Check API key is correct format: `sk-ant-api03-...`
- Verify no extra spaces or quotes around the key

### Issue: "Port 8000 already in use"

**Solution:**
```bash
# Option 1: Kill process on port 8000
lsof -ti:8000 | xargs kill -9

# Option 2: Use different port
cd backend
uv run uvicorn app:app --reload --port 8001
```

### Issue: "ModuleNotFoundError"

**Solution:**
```bash
# Reinstall dependencies
uv sync --force
```

### Issue: "ChromaDB permission errors"

**Solution:**
```bash
# Remove ChromaDB directory and restart
rm -rf backend/chroma_db
./run.sh
```

### Issue: "Embedding model download fails"

**Cause:** First run downloads `all-MiniLM-L6-v2` (~90MB)

**Solution:**
- Ensure internet connection
- Wait for download to complete
- Model caches to `~/.cache/huggingface/`

### Issue: "No courses loaded"

**Solution:**
- Check `docs/` directory exists and contains `.txt` files
- Verify file format matches expected structure
- Check server logs for specific errors

---

## Stopping the Application

**Press `Ctrl+C` in the terminal:**
```
^C
INFO:     Shutting down
INFO:     Waiting for application shutdown.
INFO:     Application shutdown complete.
INFO:     Finished server process [12346]
```

---

## Development Mode vs Production

### Current Setup (Development)

- `--reload` flag enables auto-restart on code changes
- CORS allows all origins (`allow_origins=["*"]`)
- No caching on static files
- Detailed error messages

### Production Recommendations

1. **Remove `--reload` flag**
   ```bash
   uv run uvicorn app:app --host 0.0.0.0 --port 8000
   ```

2. **Restrict CORS** (`app.py:25-32`)
   ```python
   app.add_middleware(
       CORSMiddleware,
       allow_origins=["https://yourdomain.com"],
       allow_credentials=True,
       allow_methods=["GET", "POST"],
       allow_headers=["Content-Type"],
   )
   ```

3. **Use production server**
   ```bash
   uv run uvicorn app:app --host 0.0.0.0 --port 8000 --workers 4
   ```

4. **Set up reverse proxy** (Nginx, Caddy, etc.)

5. **Enable HTTPS**

---

## File Structure

```
starting-ragchatbot-codebase/
├── backend/
│   ├── app.py              # FastAPI application
│   ├── config.py           # Configuration
│   ├── rag_system.py       # RAG orchestrator
│   ├── document_processor.py
│   ├── vector_store.py
│   ├── ai_generator.py
│   ├── session_manager.py
│   ├── search_tools.py
│   ├── models.py
│   └── chroma_db/          # Created at runtime (vector store)
├── frontend/
│   ├── index.html          # Web UI
│   ├── script.js
│   └── style.css
├── docs/                    # Course materials (create if missing)
│   ├── course1_script.txt
│   └── ...
├── .env                     # Your API key (create from .env.example)
├── .env.example
├── pyproject.toml          # Python dependencies
├── uv.lock                 # Dependency lock file
├── run.sh                  # Startup script
└── README.md
```

---

## Useful Commands

### Check Server Status
```bash
curl http://localhost:8000/api/courses
```

### View Logs
The server outputs logs to terminal in real-time.

### Clear Vector Database
```bash
rm -rf backend/chroma_db
# Restart server to rebuild
```

### Update Dependencies
```bash
uv sync --upgrade
```

### Run in Background (Linux/macOS)
```bash
nohup ./run.sh > app.log 2>&1 &
# View logs: tail -f app.log
# Stop: pkill -f uvicorn
```

---

## API Endpoints

### POST `/api/query`
Query course materials

**Request:**
```json
{
  "query": "What are numpy arrays?",
  "session_id": "session_1" // optional
}
```

**Response:**
```json
{
  "answer": "NumPy arrays are...",
  "sources": ["Course X - Lesson Y"],
  "session_id": "session_1"
}
```

### GET `/api/courses`
Get course statistics

**Response:**
```json
{
  "total_courses": 4,
  "course_titles": [
    "Introduction to Python",
    "Advanced Python",
    "Data Science Basics",
    "Machine Learning 101"
  ]
}
```

---

## Performance Monitoring

### Resource Usage

**First Run:**
- Downloads embedding model (~90MB)
- Processes and embeds documents
- Takes 30-60 seconds depending on docs

**Subsequent Runs:**
- Uses cached embeddings
- Starts in ~5 seconds

**Memory:**
- Base: ~200MB
- + Embedding model: ~100MB
- + ChromaDB: ~50-200MB (depends on document count)
- **Total: ~350-500MB**

**CPU:**
- Idle: Minimal
- Query processing: 1 spike per query (~1-2 seconds)
- Embedding: CPU-intensive on first run

---

## Next Steps

1. **Test the application:**
   - Open `http://localhost:8000`
   - Try suggested questions
   - Ask custom questions about courses

2. **Add your own courses:**
   - Create course documents in `docs/`
   - Follow the expected format
   - Restart server

3. **Customize configuration:**
   - Edit `backend/config.py`
   - Adjust chunk size, overlap, results count
   - Change AI model or embedding model

4. **Explore the API:**
   - Visit `http://localhost:8000/docs`
   - Test endpoints interactively

---

## Additional Resources

- **Anthropic Documentation**: https://docs.anthropic.com/
- **ChromaDB Documentation**: https://docs.trychroma.com/
- **FastAPI Documentation**: https://fastapi.tiangolo.com/
- **uv Documentation**: https://docs.astral.sh/uv/

---

## Quick Reference

```bash
# Setup
uv sync
cp .env.example .env
# Edit .env with your API key

# Run
./run.sh

# Access
open http://localhost:8000

# Stop
Ctrl+C

# Clear database
rm -rf backend/chroma_db

# View API docs
open http://localhost:8000/docs
```
