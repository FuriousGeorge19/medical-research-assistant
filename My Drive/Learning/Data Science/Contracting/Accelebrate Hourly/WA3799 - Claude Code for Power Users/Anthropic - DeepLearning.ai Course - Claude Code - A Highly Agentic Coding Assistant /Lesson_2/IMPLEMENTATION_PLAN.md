# Implementation Plan: Add '+ NEW CHAT' Button

## Overview
Add a prominent '+ NEW CHAT' button to the left sidebar that clears the conversation and starts a new session without page reload.

## Changes Required

### 1. **HTML (index.html)** - Add button above Courses section
- Insert new `sidebar-section` div **before** the Courses section (before line 23)
- Add button with id `newChatButton`
- Structure: Simple button without collapsible details (unlike other sections)

### 2. **CSS (style.css)** - Style the button to match existing sections
- Add `.new-chat-button` class matching existing section header styles:
  - Same uppercase text, letter-spacing, font-weight as `.stats-header`/`.suggested-header`
  - Use primary button colors for prominence
  - Add hover effects with color transition and subtle transform
  - Full width with padding matching `.suggested-item` pattern
- Ensure proper spacing with existing `.sidebar-section` margins

### 3. **JavaScript (script.js)** - Wire up click handler
- Add event listener in `setupEventListeners()` function (after line 40)
- Call existing `createNewSession()` function on click
- **No other changes needed** - `createNewSession()` already:
  - Clears `currentSessionId` (backend will create new session on next query)
  - Clears chat display (`chatMessages.innerHTML = ''`)
  - Shows welcome message

### 4. **Backend** - NO CHANGES NEEDED
- Existing session management already handles this:
  - When `session_id` is `null`, backend creates new session
  - Old sessions remain in memory but are abandoned
  - No cleanup endpoint needed (sessions are in-memory only)

## Styling Details
Button will have:
- Uppercase text with "+" prefix
- Primary color (`--primary-color: #2563eb`)
- Hover: brighter color, slight transform
- Same font-size (0.875rem) as other sidebar headers
- Distinct from other sections (solid background vs transparent)

## Files Modified
1. `frontend/index.html` - Add button HTML (1 new section, ~6 lines)
2. `frontend/style.css` - Add button styles (~20 lines)
3. `frontend/script.js` - Add event listener (3 lines)

**Total: 3 files, ~30 lines of code**
