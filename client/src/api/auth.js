import api from './axios'

// Pozivi auth API-ja (engine/app/api/auth.py). Svaka funkcija vraća samo telo odgovora.

/** Vraća { access_token, user }. */
export async function login(email, password) {
  const { data } = await api.post('/api/auth/login', { email, password })
  return data
}

/** Stavlja trenutni token na crnu listu na serveru. */
export async function logout() {
  await api.post('/api/auth/logout')
}

/** Vraća prijavljenog korisnika. */
export async function getMe() {
  const { data } = await api.get('/api/auth/me')
  return data
}
