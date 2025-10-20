### Document Processing Overview

The `DocumentProcessor` class in `document_processor.py` handles parsing and chunking course documents. Here's how it works:

#### Key Methods

##### 1. File Reading (`read_file`) - Lines 13-21
- Reads files with UTF-8 encoding
- Falls back to error-ignoring mode if UTF-8 fails
- Returns the full text content

##### 2. Text Chunking (`chunk_text`) - Lines 25-91

This is the core chunking algorithm:

- **Normalize whitespace**: Cleans up extra spaces/newlines
- **Sentence splitting**: Uses smart regex to split on sentence boundaries (`.`, `!`, `?`) while avoiding common abbreviations
- **Build chunks**:
  - Iterates through sentences, adding them to a chunk until `chunk_size` limit is reached
  - Creates chunks that respect sentence boundaries (doesn't cut mid-sentence)
- **Overlap handling**:
  - Counts backwards from end of chunk to include overlapping sentences
  - Ensures context continuity between chunks
  - Configurable via `chunk_overlap` parameter

##### 3. Course Document Processing (`process_course_document`) - Lines 97-259

This method parses structured course files:

**Expected Format:**
```
Course Title: [title]
Course Link: [url]
Course Instructor: [instructor]

Lesson 0: [lesson title]
Lesson Link: [link]
[lesson content]

Lesson 1: [next lesson]
...
```

**Processing Steps:**

1. **Extract Course Metadata** (lines 110-146):
   - Parses first 3-4 lines for course title, link, and instructor
   - Creates a `Course` object

2. **Parse Lessons** (lines 148-218):
   - Identifies lesson markers: `Lesson X: [title]`
   - Optionally captures lesson links from next line
   - Collects all content until next lesson marker

3. **Chunk Lessons** (lines 182-197):
   - Calls `chunk_text()` on each lesson's content
   - Adds context prefix to first chunk: `"Lesson {num} content: {chunk}"`
   - Creates `CourseChunk` objects with metadata:
     - Course title
     - Lesson number
     - Sequential chunk index

4. **Fallback** (lines 245-257):
   - If no lessons found, treats entire document as one unit
   - Still chunks for manageable size

#### Example Flow

```python
# Input file (course1_script.txt):
Course Title: Python Basics
Course Instructor: John Doe

Lesson 0: Introduction
Welcome to Python. This is...

Lesson 1: Variables
Variables store data...

# Processing:
1. Read file → full text
2. Parse metadata → Course(title="Python Basics", instructor="John Doe")
3. Split into lessons → Lesson 0 content, Lesson 1 content
4. Chunk each lesson → Multiple chunks per lesson (if long)
5. Add metadata → CourseChunk(content, course_title, lesson_number, chunk_index)
```

#### Key Design Choices

- **Sentence-based chunking**: Maintains semantic coherence
- **Configurable overlap**: Prevents context loss at boundaries
- **Metadata preservation**: Every chunk knows its course and lesson
- **Context prefixing**: First chunk includes "Lesson X content:" for clarity
- **Robust parsing**: Handles missing metadata gracefully

This approach ensures that when chunks are retrieved by the vector store, they retain enough context to be meaningful and can be traced back to their source lesson.

#### Code Reference

Full implementation: `backend/document_processor.py`
