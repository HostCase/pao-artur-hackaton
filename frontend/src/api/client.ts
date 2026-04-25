import axios from 'axios'

// Переключается между mock и боевым backend через env-переменную
// VITE_API_BASE_URL=http://localhost:8001 → mock (VC1)
// VITE_API_BASE_URL=http://localhost:8080 → боевой backend (BC)
const BASE_URL = import.meta.env.VITE_API_BASE_URL ?? ''

export const apiClient = axios.create({
  baseURL: BASE_URL,
  headers: { 'Content-Type': 'application/json' },
})

// Интерцептор: добавляем JWT из localStorage
apiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem('jwt')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// Интерцептор: обработка 401
apiClient.interceptors.response.use(
  (res) => res,
  (err) => {
    if (err.response?.status === 401) {
      localStorage.removeItem('jwt')
      window.location.href = '/login'
    }
    return Promise.reject(err)
  }
)
