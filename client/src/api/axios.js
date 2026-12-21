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

// Na ovim adresama 401 ne znači isteklu sesiju: pri prijavi je to pogrešna
// lozinka, a odjava ionako briše sesiju.
const IGNORE_401 = ['/api/auth/login', '/api/auth/logout']

// AuthContext ovde prijavljuje šta treba uraditi kad server odbije token.
// Tako ovaj fajl ne mora da zna ništa o React-u.
let onUnauthorized = null

export function setOnUnauthorized(handler) {
  onUnauthorized = handler
}

// Izvršava se posle svakog odgovora. Greška se uvek prosleđuje dalje (throw),
// da i komponenta koja je poslala zahtev može da je obradi.
api.interceptors.response.use(
  (response) => response,
  (error) => {
    // error.response ne postoji kad server nije dostupan, pa se tada sesija ne dira
    if (error.response?.status === 401 && !IGNORE_401.includes(error.config.url)) {
      // Zakasneli odgovor za stari token ne sme da obriše novu sesiju
      const token = localStorage.getItem(TOKEN_KEY)
      if (token && error.config.headers.Authorization === `Bearer ${token}`) {
        onUnauthorized?.(error.response.data?.error)
      }
    }
    throw error
  },
)

export default api
