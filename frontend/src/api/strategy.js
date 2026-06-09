const API_URL = "http://127.0.0.1:8000"

function getHeaders() {
  const token = localStorage.getItem("token")
  return {
    "Content-Type": "application/json",
    ...(token ? { Authorization: `Bearer ${token}` } : {})
  }
}

export async function generateStrategy(brief, research = {}) {
  const response = await fetch(`${API_URL}/api/strategy`, {
    method: "POST",
    headers: getHeaders(),
    body: JSON.stringify({ ...brief, research }),
  })
  if (!response.ok) throw new Error("Erreur serveur")
  const data = await response.json()
  return { ...data.strategy, _id: data.id }
}

export async function saveFullStrategy(briefId, fullStrategy) {
  const response = await fetch(`${API_URL}/api/strategy/${briefId}`, {
    method: "PUT",
    headers: getHeaders(),
    body: JSON.stringify({ full_strategy: fullStrategy }),
  })
  if (!response.ok) throw new Error("Erreur sauvegarde finale")
  return response.json()
}

export async function generateContent(strategy) {
  const response = await fetch(`${API_URL}/api/copywrite`, {
    method: "POST",
    headers: getHeaders(),
    body: JSON.stringify({ strategy }),
  })
  if (!response.ok) throw new Error("Erreur copywriter")
  const data = await response.json()
  return data.content
}

export async function generateChannels(strategy) {
  const response = await fetch(`${API_URL}/api/channels`, {
    method: "POST",
    headers: getHeaders(),
    body: JSON.stringify({ strategy }),
  })
  if (!response.ok) throw new Error("Erreur channels")
  const data = await response.json()
  return data.channels
}

export async function generateContentPlan(strategy, channels) {
  const response = await fetch(`${API_URL}/api/content-plan`, {
    method: "POST",
    headers: getHeaders(),
    body: JSON.stringify({ strategy, channels }),
  })
  if (!response.ok) throw new Error("Erreur content plan")
  const data = await response.json()
  return data.content_plan
}

export async function generateSchedule(strategy, channels, content_plan) {
  const response = await fetch(`${API_URL}/api/schedule`, {
    method: "POST",
    headers: getHeaders(),
    body: JSON.stringify({ strategy, channels, content_plan }),
  })
  if (!response.ok) throw new Error("Erreur schedule")
  const data = await response.json()
  return data.schedule
}

export async function getHistory() {
  const response = await fetch(`${API_URL}/api/history`, {
    method: "GET",
    headers: getHeaders(),
  })
  if (!response.ok) throw new Error("Erreur lors de la récupération de l'historique")
  const data = await response.json()
  return data.briefs
}

export async function generateResearch(brief) {
  const response = await fetch(`${API_URL}/api/research`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ brief }),
  })
  if (!response.ok) throw new Error("Erreur researcher")
  const data = await response.json()
  return data.research
}


export async function deleteStrategy(briefId) {
  const response = await fetch(`${API_URL}/api/strategy/${briefId}`, {
    method: "DELETE",
    headers: getHeaders(),
  })
  if (!response.ok) throw new Error("Erreur suppression")
  return response.json()
}

export async function generateCampaign(brief) {
  const response = await fetch(`${API_URL}/api/campaigns`, {
    method: "POST",
    headers: getHeaders(),
    body: JSON.stringify(brief),
  })
  if (!response.ok) throw new Error("Erreur serveur")
  return response.json()
}

export async function sendChatMessage(message, history, strategyContext, briefContext) {
  const response = await fetch(`${API_URL}/api/chat`, {
    method: "POST",
    headers: getHeaders(),
    body: JSON.stringify({
      message,
      conversation_history: history,
      strategy_context: strategyContext,
      brief_context: briefContext,
    }),
  })
  if (!response.ok) throw new Error("Erreur chatbot")
  const data = await response.json()
  return data.response
}