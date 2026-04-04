const API_URL = "http://127.0.0.1:8000"

export async function generateContent(strategy) {
  const response = await fetch(`${API_URL}/api/copywrite`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ strategy }),
  })

  if (!response.ok) throw new Error("Erreur copywriter")

  const data = await response.json()
  return data.content
}

export async function generateStrategy(brief) {
  const response = await fetch(`${API_URL}/api/strategy`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(brief),
  })

  if (!response.ok) {
    throw new Error("Erreur serveur")
  }

  const data = await response.json()
  return data.strategy
}