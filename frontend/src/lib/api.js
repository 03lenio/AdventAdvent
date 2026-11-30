export class ApiError extends Error {
  /**
   * @param {number} status
   * @param {any} data
   */
  constructor(status, data) {
    super(data?.error || `HTTP ${status}`)
    this.status = status
    this.data = data
  }
}

/**
 * Kleiner fetch-Wrapper für die Flask-API.
 * @param {string} path
 * @param {{ method?: string, body?: any }} [options]
 */
export async function api(path, { method = 'GET', body } = {}) {
  const res = await fetch(`/api${path}`, {
    method,
    credentials: 'same-origin',
    headers: body !== undefined ? { 'Content-Type': 'application/json' } : undefined,
    body: body !== undefined ? JSON.stringify(body) : undefined,
  })
  const data = await res.json().catch(() => null)
  if (!res.ok) throw new ApiError(res.status, data)
  return data
}
