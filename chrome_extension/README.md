# Tags Server Chrome Extension

This extension allows you to quickly tag the current web page you are viewing by sending its URL to the Tags Server.

## Installation

1. Open Chrome and navigate to `chrome://extensions/`.
2. Enable **Developer mode** using the toggle in the top right corner.
3. Click **Load unpacked**.
4. Select the `chrome_extension` folder in this project.

## Usage

1. Ensure the Tags Server backend is running (`python app.py` on port 5001).
2. Click the Tags Server Grabber icon in your Chrome toolbar.
3. Click **Tag Current Page**.
4. The status will update once the tags have been successfully generated and stored.
