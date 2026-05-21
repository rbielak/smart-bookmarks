document.getElementById('grabBtn').addEventListener('click', async () => {
  const statusDiv = document.getElementById('status');
  statusDiv.textContent = 'Getting current tab...';

  try {
    const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
    if (!tab || !tab.url) {
      statusDiv.textContent = 'Error: Could not get tab URL.';
      return;
    }

    const url = tab.url;
    statusDiv.textContent = `Sending URL: ${url}`;

    const response = await fetch('http://localhost:5001/tag', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({ url: url })
    });

    if (response.ok) {
      const data = await response.json();
      statusDiv.textContent = 'Success! Tags generated.';
      console.log('Server response:', data);
    } else {
      const errorData = await response.json().catch(() => ({}));
      statusDiv.textContent = `Error: ${response.status} ${errorData.error || ''}`;
    }
  } catch (error) {
    statusDiv.textContent = `Fetch error: ${error.message}`;
    console.error(error);
  }
});

document.getElementById('searchBtn').addEventListener('click', async () => {
  const query = document.getElementById('searchInput').value.trim();
  const statusDiv = document.getElementById('status');
  const resultsDiv = document.getElementById('searchResults');

  if (!query) {
    statusDiv.textContent = 'Please enter a search term.';
    return;
  }

  statusDiv.textContent = 'Searching...';
  resultsDiv.innerHTML = '';

  try {
    const response = await fetch(`http://localhost:5001/search?q=${encodeURIComponent(query)}`);
    
    if (response.ok) {
      const data = await response.json();
      statusDiv.textContent = `Found ${data.count} result${data.count === 1 ? '' : 's'}.`;
      
      if (data.count > 0) {
        const ul = document.createElement('ul');
        data.results.forEach(res => {
          const li = document.createElement('li');
          const a = document.createElement('a');
          a.href = res.url;
          a.textContent = res.title || res.url;
          a.target = '_blank';
          a.title = res.url; // Show URL on hover
          li.appendChild(a);
          ul.appendChild(li);
        });
        resultsDiv.appendChild(ul);
      }
    } else {
      const errorData = await response.json().catch(() => ({}));
      statusDiv.textContent = `Search Error: ${response.status} ${errorData.error || ''}`;
    }
  } catch (error) {
    statusDiv.textContent = `Search fetch error: ${error.message}`;
    console.error(error);
  }
});

document.getElementById('searchInput').addEventListener('keypress', (e) => {
  if (e.key === 'Enter') {
    document.getElementById('searchBtn').click();
  }
});


