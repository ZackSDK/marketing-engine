const API_URL = "http://127.0.0.1:8000"

export async function login(email, password) {
  const formData = new URLSearchParams()
  formData.append('username', email) // OAuth2 utilise 'username'
  formData.append('password', password)

  const response = await fetch(`${API_URL}/api/auth/login`, {
    method: "POST",
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
    body: formData,
  })

  if (!response.ok) {
    const error = await response.json()
    throw new Error(error.detail || "Erreur de connexion")
  }

  return response.json() // { access_token, token_type }
}

export async function register(email, password) {
  const response = await fetch(`${API_URL}/api/auth/register`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  })

  if (!response.ok) {
    const error = await response.json()
    throw new Error(error.detail || "Erreur d'inscription")
  }

  return response.json()
}

export function logout() {
  localStorage.removeItem("token")
  window.location.reload()
}
