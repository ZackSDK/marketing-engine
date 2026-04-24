const API_URL = "http://127.0.0.1:8000"

export async function generateStrategy(brief) {
  const response = await fetch(`${API_URL}/api/strategy`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(brief),
  })
  if (!response.ok) throw new Error("Erreur serveur")
  const data = await response.json()
  return data.strategy
}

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

export async function generateChannels(strategy) {
  const response = await fetch(`${API_URL}/api/channels`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ strategy }),
  })
  if (!response.ok) throw new Error("Erreur channels")
  const data = await response.json()
  return data.channels
}

export async function generateContentPlan(strategy, channels) {
  const response = await fetch(`${API_URL}/api/content-plan`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ strategy, channels }),
  })
  if (!response.ok) throw new Error("Erreur content plan")
  const data = await response.json()
  return data.content_plan
}

export async function generateSchedule(strategy, channels, content_plan) {
  const response = await fetch(`${API_URL}/api/schedule`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ strategy, channels, content_plan }),
  })
  if (!response.ok) throw new Error("Erreur schedule")
  const data = await response.json()
  return data.schedule
}