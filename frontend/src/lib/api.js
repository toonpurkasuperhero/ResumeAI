import axios from 'axios'

const api = axios.create({
  baseURL: '/api/v1',
  headers: { 'Content-Type': 'application/json' },
})

// Inject auth token on every request
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

// Auto-refresh on 401
api.interceptors.response.use(
  (res) => res,
  async (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('access_token')
      localStorage.removeItem('refresh_token')
      window.location.href = '/login'
    }
    return Promise.reject(error)
  },
)

export default api

// ── Auth ──────────────────────────────────────────────────────
export const authApi = {
  register: (data) => api.post('/auth/register', data),
  login: (data) => api.post('/auth/login', data),
  refresh: (refreshToken) => api.post('/auth/refresh', { refresh_token: refreshToken }),
}

// ── Users ─────────────────────────────────────────────────────
export const usersApi = {
  me: () => api.get('/users/me'),
  update: (data) => api.patch('/users/me', data),
  referral: () => api.get('/users/me/referral'),
}

// ── Resumes ───────────────────────────────────────────────────
export const resumeApi = {
  uploadUrl: (fileName) => api.post(`/resumes/upload-url?file_name=${encodeURIComponent(fileName)}`),
  create: (formData) => api.post('/resumes', formData, { headers: { 'Content-Type': 'multipart/form-data' } }),
  get: (id) => api.get(`/resumes/${id}`),
  list: (params) => api.get('/resumes', { params }),
  delete: (id) => api.delete(`/resumes/${id}`),
}

// ── Billing ───────────────────────────────────────────────────
export const billingApi = {
  checkout: (plan) => api.post('/billing/checkout', { plan }),
  portal: () => api.post('/billing/portal'),
  subscription: () => api.get('/billing/subscription'),
  usage: () => api.get('/billing/usage'),
}
