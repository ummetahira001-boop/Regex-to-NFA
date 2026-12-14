# Thompson NFA Regex Tester & Visualizer

Files included:
- `thompson_nfa.py`: Your original Thompson's Construction & NFA matching Python implementation.
- `app.py`: FastAPI backend exposing `/api/compile`, `/api/match`, and `/api/batch-match` using `thompson_nfa.py`.
- `index.html`: Standalone web interface (works immediately in any browser and can also connect to `app.py`).

## Run the FastAPI Backend
```bash
pip install fastapi uvicorn
uvicorn app:app --reload
```
