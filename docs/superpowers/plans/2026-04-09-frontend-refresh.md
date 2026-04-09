# Frontend Refresh Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Rebuild the static frontend into a polished two-column reading assistant interface while preserving the current RAG workflow and API contract.

**Architecture:** Keep the frontend as static HTML, CSS, and JavaScript. Restructure the page into a compact header, operational sidebar, and richer conversation workspace, with citations attached to answers instead of isolated at the bottom.

**Tech Stack:** HTML, CSS, JavaScript, FastAPI static serving, pytest

---

## File Map

- Modify: `web/index.html`
- Modify: `web/style.css`
- Modify: `web/app.js`
- Modify: `tests/test_health.py`

### Task 1: Add failing test for the new page shell

**Files:**
- Modify: `tests/test_health.py`

- [ ] **Step 1: Write the failing test**

```python
def test_root_serves_workspace_shell():
    response = client.get("/")

    assert response.status_code == 200
    assert 'class="workspace-shell"' in response.text
    assert 'id="kb-panel"' in response.text
    assert 'id="conversation-panel"' in response.text
```

- [ ] **Step 2: Run test to verify it fails**

Run: `D:\program\python311\python.exe -m pytest tests/test_health.py::test_root_serves_workspace_shell -v`
Expected: FAIL because the current HTML does not include the new shell structure

- [ ] **Step 3: Write minimal implementation**

Replace `web/index.html` with a structured layout containing:
- compact header band
- left knowledge-base panel
- right conversation panel
- inline evidence container under the answer stream

Update `web/style.css` to define the new layout tokens and responsive grid.

Update `web/app.js` so answers render with inline evidence cards tied to each response and status information updates the knowledge panel.

- [ ] **Step 4: Run test to verify it passes**

Run: `D:\program\python311\python.exe -m pytest tests/test_health.py::test_root_serves_workspace_shell -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add tests/test_health.py web/index.html web/style.css web/app.js
git commit -m "feat: refresh frontend workspace layout"
```

### Task 2: Verify full application after refresh

**Files:**
- Modify: `web/index.html`
- Modify: `web/style.css`
- Modify: `web/app.js`

- [ ] **Step 1: Run focused frontend verification**

Run: `D:\program\python311\python.exe -m pytest tests/test_health.py -v`
Expected: PASS

- [ ] **Step 2: Run full suite**

Run: `D:\program\python311\python.exe -m pytest -v`
Expected: PASS

- [ ] **Step 3: Manual smoke check**

Run: `D:\program\python311\python.exe -m uvicorn app.main:app --reload`
Expected: root page renders the redesigned workspace with sidebar, chat area, and inline sources

- [ ] **Step 4: Commit**

```bash
git add web/index.html web/style.css web/app.js tests/test_health.py
git commit -m "test: verify redesigned frontend"
```

## Self-Review

- Spec coverage: header, sidebar, conversation-first layout, inline evidence, restrained literary tone, and responsive behavior are all covered by the single focused frontend task.
- Placeholder scan: no TODO or deferred instructions remain.
- Type consistency: the plan preserves the current API payload names `use_samples` and `question`.
