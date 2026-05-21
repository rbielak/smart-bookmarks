# Tags Server: Project Context & Guidelines

## Project Overview
Tags Server is a full-stack application that extracts descriptive tags from web pages. It uses a Flask-based REST API to fetch and parse HTML, and an AI model via LM Studio to generate relevant tags. Extracted tags are persisted in a local database for later retrieval and searching. The application includes a React + TypeScript frontend and a Chrome extension for easy tag generation while browsing.

- **Backend:** Flask, BeautifulSoup4 (parsing), `lmstudio` (AI tag generation), `curl_cffi` (impersonated requests), SQLite (persistence).
- **Frontend:** React, TypeScript, Vite.
- **Chrome Extension:** Browser tool for quick tagging of current pages.
- **Infrastructure:** Docker (multi-stage build), Gunicorn (production server).

## Building and Running

### Backend
1. **Initialize Environment:**
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # Windows: .venv\Scripts\activate
   ```
2. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
3. **Run Server:**
   ```bash
   python app.py
   ```
   *The server runs on http://localhost:5001 by default.*

### AI Integration
The backend requires an **LM Studio** server running locally:
- **Server Address:** `localhost:1234` (Configured as `LMS_SERVER` in `app.py`)
- Ensure a model is loaded in LM Studio before making requests.

### Frontend
1. **Setup:**
   ```bash
   cd frontend
   npm install
   ```
2. **Development Mode:**
   ```bash
   npm run dev
   ```
   *Runs on http://localhost:5173. Note that the frontend explicitly targets `http://localhost:5001/tag` for API calls.*
3. **Production Build:**
   ```bash
   npm run build
   ```
   *Builds into `frontend/dist/`, which is served by the Flask app.*

### Testing
- Run `python test_api.py` to verify the `/tag` endpoint. Ensure the backend is running on port 5001 first.

### Docker
1. **Build:**
   ```bash
   docker build -t tags-server .
   ```
2. **Run:**
   ```bash
   docker run -p 5001:5001 tags-server
   ```

## Development Conventions

- **Frontend Service:** Flask serves the frontend from `frontend/dist`. Always ensure the frontend is built (`npm run build`) when testing the combined application.
- **Request Impersonation:** Use `curl_cffi` for web requests to bypass basic anti-bot measures by impersonating a Chrome browser.
- **Context Management:** The tag extraction logic in `app.py` automatically chunks text based on the AI model's context length to avoid overflow.
- **Persistence:** Tags and page metadata (URL, Title) are stored in `tags.db` using the `Storage` class in `storage.py`.
- **API Endpoints:**
    - `POST /tag`: Extracts tags from a given URL and saves them.
    - `GET/POST /search?q=<regex>`: Searches for tags using regular expressions.
- **Error Handling:** The `/tag` endpoint handles both JSON and form data payloads.

## Key Files
- `app.py`: Core backend logic, API endpoints, and AI integration.
- `storage.py`: SQLite persistence layer logic.
- `tags.db`: SQLite database file.
- `chrome_extension/`: Source for the Chrome extension "Grabber".
- `frontend/src/App.tsx`: Main React component.
- `test_api.py`: Endpoint validation script.
- `Dockerfile`: Multi-stage build configuration.
- `requirements.txt`: Backend dependency list.
