import requests
import json

def test_tag_endpoint(url_to_parse):
    api_url = "http://localhost:5001/tag"
    payload = {"url": url_to_parse}
    headers = {"Content-Type": "application/json"}

    print(f"Testing {api_url} with URL: {url_to_parse}...")

    try:
        response = requests.post(api_url, data=json.dumps(payload), headers=headers)
        
        if response.status_code == 200:
            result = response.json()
            print("\nSuccess!")
            print(f"URL: {result.get('url')}")
            # Print the first 500 characters of the extracted text
            text = result.get('text', '')
            print(f"Extracted Text (first 500 chars):\n{text[:500]}...")
        else:
            print(f"\nError: Received status code {response.status_code}")
            print(f"Response: {response.text}")

    except requests.exceptions.ConnectionError:
        print("\nError: Could not connect to the server. Is app.py running on http://localhost:5000?")
    except Exception as e:
        print(f"\nAn unexpected error occurred: {e}")

if __name__ == "__main__":
    # Test with a simple, reliable URL
    test_tag_endpoint("https://example.com")
