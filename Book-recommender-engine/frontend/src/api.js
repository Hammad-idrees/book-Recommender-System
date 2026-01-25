function apiBase() {
  // If you want to override, set VITE_API_BASE_URL in a .env file.
  return import.meta.env.VITE_API_BASE_URL || ''
}

async function requestJson(path) {
  const res = await fetch(`${apiBase()}${path}`)
  const isJson = res.headers.get('content-type')?.includes('application/json')
  const payload = isJson ? await res.json() : await res.text()
  if (!res.ok) {
    // FastAPI typically returns: { detail: ... }
    const detail = typeof payload === 'object' && payload ? payload.detail : undefined
    if (detail && typeof detail === 'object' && detail.message) {
      const err = new Error(detail.message)
      err.suggestions = Array.isArray(detail.suggestions) ? detail.suggestions : []
      throw err
    }
    const msg = typeof payload === 'string' ? payload : JSON.stringify(payload)
    throw new Error(msg)
  }
  return payload
}

export async function getPopular() {
  return requestJson('/api/popular')
}

export async function searchTitles(query, limit = 10) {
  const params = new URLSearchParams({ query, limit: String(limit) })
  return requestJson(`/api/search?${params.toString()}`)
}

export async function getRecommendations(title, k = 5) {
  const params = new URLSearchParams({ title, k: String(k) })
  return requestJson(`/api/recommend?${params.toString()}`)
}

