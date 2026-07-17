import os
from typing import Any

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from bs4 import BeautifulSoup
import lmstudio as lms
from curl_cffi import requests
from openai import OpenAI

import storage

# Initialize Flask with static folder pointing to the frontend build
app = Flask(__name__, static_folder='frontend/dist', static_url_path='')
CORS(app) 
LMS_SERVER = "localhost:1234"

SYSTEM_PROMPT = "Do not output any internal reasoning steps"
PROMPT = """
    Extract 8 search tags from the following text and return only the tags 
    in this format:  ["tag1", "tag2", "tag3"] : % s
"""

Storage = storage.Storage()
@app.route('/')
def serve():
    return send_from_directory(app.static_folder, 'index.html')


@app.route('/tag', methods=['POST'])
def tag():
    app.logger.info(f"Received request for /tag")
    # Handle both JSON and form data
    data = request.get_json(silent=True)
    if data and 'url' in data:
        url = data['url']
    else:
        url = request.form.get('url')

    if not url:
        return jsonify({"error": "Missing 'url' parameter"}), 400

    try:
        # Fetch the page content impersonating a browser
        response = requests.get(url, impersonate="chrome110", timeout=10)
        response.raise_for_status()

        response, title = tags_from_text(response.text)

        Storage.save(url, title, response.lower().split(","))

        return jsonify({"url": url, "title": title, "text": response})

    except requests.exceptions.RequestException as e:
        return jsonify({"error": f"Failed to fetch URL: {str(e)}"}), 400
    except Exception as e:
        return jsonify({"error": f"An error occurred: {str(e)}"}), 500


def make_list(param):
    # Input is a string that looks like a list.
    clean_param = param.replace("[", "").replace("]", "").replace("'", "").replace('"', "")
    result = clean_param.split(",")
    return result


def tags_from_text(text: str) -> tuple[str | None, Any]:
    # Parse with BeautifulSoup
    soup = BeautifulSoup(text, 'html.parser')

    # Extract the page title
    title = soup.title.string.strip() if soup.title and soup.title.string else None

    # Remove script and style elements to get cleaner text
    for script_or_style in soup(["script", "style"]):
        script_or_style.decompose()

    # Extract plain text
    text = soup.get_text(separator=' ', strip=True)

    # Chunk the text to avoid overflowing context window
    all_tags = set()

    if os.getenv("USE_OPENAI", "true").lower() in ("true", "1", "yes"):
        call_llm_openai(all_tags, text)
    else:
        call_llm(all_tags, text)

    # Combine results and clean up (basic deduplication)
    combined_tags = ", ".join(all_tags)
    
    return combined_tags, title


def call_llm(all_tags: set[Any], text: str):
    with lms.Client(LMS_SERVER) as client:
        model = client.llm.model()
        context_length = model.get_context_length()
        chunks = [text[i:i + context_length] for i in range(0, len(text), context_length)]
        for chunk in chunks:
            app.logger.info(f"Processing chunk of size {len(chunk)}")
            response = model.respond(PROMPT % chunk)
            print(f"Response: {len(response.content)}")
            response_chunks = response.content.strip().split("<channel|>")
            if len(response_chunks) > 1:
                all_tags.update(make_list(response_chunks[1].strip()))
            else:
                all_tags.update(make_list(response.content.strip()))


def call_llm_openai(all_tags: set[Any], text: str):
    api_key = os.getenv("OPENAI_API_KEY", "not_needed")
    base_url = os.getenv("OPENAI_BASE_URL", "http://localhost:1234/v1")
    model_name = os.getenv("OPENAI_MODEL", "local-model")
    
    client = OpenAI(api_key=api_key, base_url=base_url)
    
    chunk_size = 64 * 1014; # Make sure to configure model for this context size
    chunks = [text[i:i + chunk_size] for i in range(0, len(text), chunk_size)]
    
    for chunk in chunks:
        app.logger.info(f"Processing chunk of size {len(chunk)} via OpenAI API")
        try:
            response = client.chat.completions.create(
                model=model_name,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": PROMPT % chunk}
                ]
            )
            content = response.choices[0].message.content
            print(f"Response: {len(content)}")
            response_chunks = content.strip().split("<channel|>")
            if len(response_chunks) > 1:
                all_tags.update(make_list(response_chunks[1].strip()))
            else:
                all_tags.update(make_list(content.strip()))
        except Exception as e:
            app.logger.error(f"Error calling OpenAI API: {e}")


@app.route('/search', methods=['GET', 'POST'])
def search():
    query = request.args.get('q') or request.form.get('q') or (request.get_json(silent=True) or {}).get('q')

    # Retrieve entries from storage
    if query:
        results = Storage.get_by_tag(query)
    else:
        return jsonify({"error": "Missing 'query' parameter"}), 400

    # Format results into a list of dictionaries
    # TODO: remove duplicate results here.
    formatted_results = [
        {
            "url": r[0],
            "title": r[1],
            "timestamp": r[2]
        } for r in results
    ]

    return jsonify({
        "query": query,
        "count": len(formatted_results),
        "results": formatted_results
    }), 200


if __name__ == '__main__':
    app.run(debug=True, port=5001)
