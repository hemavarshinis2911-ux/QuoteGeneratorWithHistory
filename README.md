# Quote Generator with History

A Flask web application that fetches random quotes on the backend from `https://dummyjson.com/quotes/random` using `requests` with a timeout, avoids saving duplicate quotes, persists unique quotes (`text`, `author`, `fetched_at`) in a SQLite `history` table, displays the current quote and up to the 10 most recent quotes, and shows a friendly message if the external API fails.

## Project Structure

```text
quote_generator_history/
├── app.py
├── requirements.txt
├── README.md
├── templates/
│   └── index.html
└── static/
    └── style.css
```

## Setup Steps

1. **Extract the ZIP archive** and open a terminal inside `quote_generator_history`:
   ```bash
   cd quote_generator_history
   ```

2. **Create and activate a virtual environment**:
   ```bash
   python -m venv .venv
   # Windows:
   .venv\Scripts\activate
   # macOS/Linux:
   source .venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   python -m pip install -r requirements.txt
   ```

## Run Steps

1. **Start the Flask server**:
   ```bash
   python app.py
   ```

2. **Open the app in your browser**:
   Visit `http://127.0.0.1:5000`.

3. **Test history persistence, duplicates, and API failure handling**:
   - Click **Get Random Quote** several times and verify each unique quote appears in the current quote card and the **Last 10 Quotes** list, and that duplicate quotes are not inserted twice.
   - Restart the Flask server (`Ctrl + C`, then `python app.py`) and refresh the page to confirm history persists in SQLite (`quotes_history.db`).
   - Test an unreachable API endpoint (for example, set `QUOTES_API_URL=http://127.0.0.1:5999/fail` before running `python app.py`) and click **Get Random Quote** to confirm a friendly message is shown while the page and existing history continue working.

## Screenshot

Save your screenshot inside `quote_generator_history` (for example, `screenshot.png`) and keep the link below:

![Quote Generator with History Screenshot](screenshot.png)
