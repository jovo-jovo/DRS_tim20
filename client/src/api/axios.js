import axios from 'axios'

export const API_URL = import.meta.env.VITE_API_URL
if (!API_URL) {
  throw new Error('Nedostaje VITE_API_URL: kopirati client/.env.example u client/.env')
}

// Pod ovim ključem se JWT čuva u localStorage
export const TOKEN_KEY = 'token'

// Svi pozivi engine-a idu preko ove instance:
//   import api from '../api/axios'
//   const { data } = await api.get('/api/locations')
const api = axios.create({ baseURL: API_URL })

// Izvršava se pre svakog zahteva: ako token postoji, dodaje ga u zaglavlje
api.interceptors.request.use((config) => {
  const token = localStorage.getItem(TOKEN_KEY)
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

export default api
