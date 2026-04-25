const TOKEN_KEY = 'etu_token'

export function getToken(): string | null {
  return localStorage.getItem(TOKEN_KEY)
}

export function setToken(token: string): void {
  localStorage.setItem(TOKEN_KEY, token)
}

export function clearToken(): void {
  localStorage.removeItem(TOKEN_KEY)
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = getToken()
  const headers: Record<string, string> = {
    'Content-Type': 'application/json',
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
    ...(options.headers as Record<string, string> | undefined),
  }

  const res = await fetch(path, { ...options, headers })

  if (res.status === 401) {
    clearToken()
    window.location.href = '/login'
    throw new Error('Сессия истекла')
  }

  if (res.status === 204) return {} as T

  const text = await res.text()

  if (!res.ok) {
    let detail: string
    try {
      const err = JSON.parse(text)
      detail = typeof err.detail === 'string'
        ? err.detail
        : JSON.stringify(err.detail)
    } catch {
      detail = text.slice(0, 200)
    }
    console.error(`[API] ${options.method ?? 'GET'} ${path} → ${res.status}:`, detail)
    throw new Error(`[${res.status}] ${detail}`)
  }

  try {
    return JSON.parse(text) as T
  } catch {
    console.error(`[API] Не удалось распарсить JSON от ${path}:`, text.slice(0, 200))
    throw new Error(`Сервер вернул не-JSON ответ: ${text.slice(0, 100)}`)
  }
}

export const api = {
  get<T>(path: string): Promise<T> {
    return request<T>(path)
  },
  post<T>(path: string, body?: unknown): Promise<T> {
    return request<T>(path, {
      method: 'POST',
      body: body !== undefined ? JSON.stringify(body) : undefined,
    })
  },
  postForm<T>(path: string, form: Record<string, string>): Promise<T> {
    const token = getToken()
    return fetch(path, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/x-www-form-urlencoded',
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
      },
      body: new URLSearchParams(form).toString(),
    }).then(async (res) => {
      const data = await res.json()
      if (!res.ok) throw new Error(data.detail ?? `Ошибка ${res.status}`)
      return data as T
    })
  },
  patch<T>(path: string, body?: unknown): Promise<T> {
    return request<T>(path, {
      method: 'PATCH',
      body: body !== undefined ? JSON.stringify(body) : undefined,
    })
  },
}
