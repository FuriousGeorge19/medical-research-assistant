### Plan: Add Clickable Source Links

This document outlines the implementation plan to make source citations clickable hyperlinks that open lesson videos in new tabs.

---

## Files to Modify

### 1. `backend/models.py`
**Purpose:** Add new `Source` model with `text` and `url` fields

**Changes:**
- Add `Source` class after `CourseChunk`
- Include `text: str` for display text
- Include `url: Optional[str]` for the hyperlink
- Keep backward compatibility with optional URL

### 2. `backend/search_tools.py` - `_format_results()` method (lines 88-114)
**Purpose:** Retrieve and include lesson/course URLs in source objects

**Changes:**
- Use existing `vector_store.get_lesson_link()` to fetch lesson URLs
- Use `vector_store.get_course_link()` as fallback
- Change `self.last_sources` from `List[str]` to `List[Dict]`
- Each source: `{"text": "Course - Lesson X", "url": "https://..."}`
- Handle cases where no URL is available (url becomes None)

### 3. `backend/app.py` - `QueryResponse` model (line 46)
**Purpose:** Update API response model to support new source structure

**Changes:**
- Change `sources: List[str]` to `sources: List[Dict[str, Optional[str]]]`
- Or use `sources: List[Source]` if using the new model
- Maintains backward compatibility (frontend can handle dict or model)

### 4. `frontend/script.js` - `addMessage()` function (lines 124-130)
**Purpose:** Render sources as clickable HTML links

**Changes:**
- Parse source objects from response data
- Check if source has URL
- Generate `<a>` tag for sources with URLs
- Use `target="_blank"` to open in new tab
- Use `rel="noopener noreferrer"` for security
- Fall back to plain text for sources without URLs
- Maintain comma-separated display format

---

## Implementation Details

### Backend Data Structure

**Current (string):**
```python
sources = ["Python Basics - Lesson 2", "Data Science - Lesson 5"]
```

**New (dict with URL):**
```python
sources = [
    {"text": "Python Basics - Lesson 2", "url": "https://course.com/lesson2"},
    {"text": "Data Science - Lesson 5", "url": "https://course.com/lesson5"}
]
```

**When URL unavailable:**
```python
sources = [
    {"text": "Python Basics - Lesson 2", "url": None}
]
```

### Frontend Rendering

**Current (plain text):**
```html
<div class="sources-content">Python Basics - Lesson 2, Data Science - Lesson 5</div>
```

**New (clickable links):**
```html
<div class="sources-content">
    <a href="https://course.com/lesson2" target="_blank" rel="noopener noreferrer">Python Basics - Lesson 2</a>,
    <a href="https://course.com/lesson5" target="_blank" rel="noopener noreferrer">Data Science - Lesson 5</a>
</div>
```

**Without URL (plain text fallback):**
```html
<div class="sources-content">Python Basics - Lesson 2</div>
```

---

## Expected Behavior

1. **Source text remains the same:** "Course Title - Lesson X"
2. **Text becomes clickable** when URL is available
3. **Opens lesson video in new tab** when clicked
4. **Falls back to plain text** if no URL exists
5. **Security:** Links use `rel="noopener noreferrer"` to prevent security issues
6. **User experience:** Links open in new tab so chat session isn't lost

---

## Data Flow

```
Document Processing (document_processor.py)
    ↓ Stores lesson links in course_catalog
Vector Store (vector_store.py)
    ↓ get_lesson_link() / get_course_link()
Search Tool (search_tools.py)
    ↓ _format_results() creates source objects with URLs
RAG System (rag_system.py)
    ↓ Passes sources through
FastAPI (app.py)
    ↓ Returns in QueryResponse
Frontend (script.js)
    ↓ Renders as <a> tags
User sees clickable sources
```

---

## Testing Checklist

- [ ] Sources with lesson links become clickable
- [ ] Sources without links display as plain text
- [ ] Links open in new tab
- [ ] Multiple sources separated by commas
- [ ] Existing functionality preserved (answers, session, etc.)
- [ ] No console errors
- [ ] API response structure validated

---

## Rollback Plan

If issues occur, revert changes in reverse order:
1. Revert frontend/script.js (users see plain text again)
2. Revert backend/app.py (API returns strings)
3. Revert backend/search_tools.py (sources back to strings)
4. Revert backend/models.py (remove Source model)

The system will function normally at each step.
