import { useState } from 'react'
import './App.css'

function App() {
  const [url, setUrl] = useState('')
  const [result, setResult] = useState<any | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const handleExtract = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!url) return

    setLoading(true)
    setError(null)
    setResult(null)

    try {
      const response = await fetch('http://localhost:5001/tag', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ url }),
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.error || 'Failed to fetch text')
      }

      setResult(data)
    } catch (err: any) {
      setError(err.message || 'An unexpected error occurred')
    } finally {
      setLoading(false)
    }
  }

  const handleSearch = async (e: React.MouseEvent) => {
    e.preventDefault()
    if (!url) return

    setLoading(true)
    setError(null)
    setResult(null)

    try {
      const response = await fetch(`http://localhost:5001/search?q=${encodeURIComponent(url)}`, {
        method: 'GET',
        headers: {
          'Accept': 'application/json',
        },
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.error || 'Search failed')
      }

      setResult(data)
    } catch (err: any) {
      setError(err.message || 'An unexpected error occurred during search')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="App">
      <h1>Tags Server</h1>
      <form onSubmit={handleExtract}>
        <div className="input-group">
          <input
            type="text"
            placeholder="Enter URL or Search Query"
            value={url}
            onChange={(e) => setUrl(e.target.value)}
            required
          />
          <div className="button-group">
            <button type="submit" disabled={loading}>
              {loading ? 'Extracting...' : 'Extract Text'}
            </button>
            <button type="button" onClick={handleSearch} disabled={loading}>
              {loading ? 'Searching...' : 'Search'}
            </button>
          </div>
        </div>
      </form>

      {error && <div className="error">{error}</div>}

      {result && (
        <div className="result">
          {result.results ? (
            <div className="search-results">
              <h2>Search Results ({result.count})</h2>
              <table>
                <thead>
                  <tr>
                    <th>Tag</th>
                    <th>Page Title</th>
                  </tr>
                </thead>
                <tbody>
                  {result.results.map((r: any, index: number) => (
                    <tr key={index}>
                      <td>{r.tag}</td>
                      <td>
                        <a href={r.url} target="_blank" rel="noopener noreferrer">
                          {r.title || r.url}
                        </a>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : (
            <>
              {result.title && <h2>{result.title}</h2>}
              {result.url && <p><em>Extracted from: {result.url}</em></p>}
              {result.text && (
                <div className="text-content">
                  {result.text}
                </div>
              )}
              {result.message && <p><strong>Message:</strong> {result.message}</p>}
              {result.query && <p><strong>Query:</strong> {result.query}</p>}
              {!result.text && !result.message && !result.results && (
                <pre>{JSON.stringify(result, null, 2)}</pre>
              )}
            </>
          )}
        </div>
      )}
    </div>
  )
}

export default App
