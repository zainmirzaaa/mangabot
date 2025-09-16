// pages/api/getRecs.js

export default async function handler(req, res) {
  if (req.method !== "GET") {
    return res.status(405).json({ error: "Method not allowed" })
  }

  const { userId, topK } = req.query
  if (!userId) {
    return res.status(400).json({ error: "Missing userId" })
  }

  const apiUrl = process.env.BACKEND_URL || "http://localhost:8000"

  try {
    const r = await fetch(apiUrl + "/recommend", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        user_id: Number(userId),
        top_k: Number(topK) || 5
      })
    })

    if (!r.ok) {
      const txt = await r.text()
      return res.status(r.status).json({ error: txt })
    }

    const data = await r.json()
    res.status(200).json(data)
  } catch (err) {
    res.status(500).json({ error: String(err) })
  }
}
