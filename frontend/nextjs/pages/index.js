import { useState } from "react"

export default function Home() {
  const [userId, setUserId] = useState(1)
  const [topK, setTopK] = useState(5)
  const [recs, setRecs] = useState([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  async function getRecs() {
    setLoading(true)
    setError(null)
    setRecs([])

    try {
      const res = await fetch(`/api/getRecs?userId=${userId}&topK=${topK}`)
      const data = await res.json()

      if (res.ok) {
        setRecs(data.recs || [])
      } else {
        setError(data.error || "Unknown error")
      }
    } catch (err) {
      setError("Failed to fetch recommendations: " + err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <main style={{ padding: 20, fontFamily: "Arial" }}>
      <h1 style={{ marginBottom: 10 }}>📚 MangaBot — Demo</h1>

      <section style={{ marginBottom: 20 }}>
        <label>User ID: </label>
        <input
          type="number"
          value={userId}
          onChange={(e) => setUserId(e.target.value)}
          style={{ marginRight: 10 }}
        />
        <label>Top K: </label>
        <input
          type="number"
          value={topK}
          onChange={(e) => setTopK(e.target.value)}
          style={{ marginRight: 10 }}
        />
        <button onClick={getRecs}>Get Recommendations</button>
      </section>

      {loading && <p>Loading recommendations…</p>}
      {error && <p style={{ color: "red" }}>⚠️ {error}</p>}

      {recs.length > 0 && (
        <section>
          <h2>Recommended Manga</h2>
          <ul>
            {recs.map((r) => (
              <li key={r.id} style={{ marginBottom: 8 }}>
                <strong>{r.title}</strong> — {r.description}
              </li>
            ))}
          </ul>
        </section>
      )}
    </main>
  )
}
