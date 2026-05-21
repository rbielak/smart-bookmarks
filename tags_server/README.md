# Tags Server

A simple Flask REST API with a React + TypeScript frontend that extracts plain text from a given URL.

## Backend Setup

1. (Optional) Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows, use `venv\Scripts\activate`
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Run the application:
   ```bash
   python app.py
   ```

## Frontend Setup

1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Run the development server:
   ```bash
   npm run dev
   ```

The frontend will be available at `http://localhost:5173`.

## Docker Deployment

To build and run both the frontend and backend together in a single container:

1. **Build the Docker image**:
   ```bash
   docker build -t tags-server .
   ```

2. **Run the container**:
   ```bash
   docker run -p 5001:5001 tags-server
   ```

Once running, you can access the application at `http://localhost:5001`.

## API Endpoint
...

### `POST /tag`

Extracts text from a URL.

#### Parameters (JSON or Form Data)
- `url`: The URL to fetch and parse.

#### Example Request
```bash
curl -X POST http://localhost:5000/tag \
     -H "Content-Type: json" \
     -d '{"url": "https://example.com"}'
```

#### Example Response
```json
{
  "text": "Example Domain This domain is for use in illustrative examples in documents. You may use this domain in literature without prior coordination or asking for permission. More information...",
  "url": "https://example.com"
}
```
