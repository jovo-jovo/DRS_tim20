import api from './axios'

// Pozivi API-ja lokacija (engine/app/api/locations.py). Svaka funkcija vraća samo telo odgovora.

/** Vraća listu svih lokacija, najnovije prve. */
export async function getLocations() {
  const { data } = await api.get('/api/locations')
  return data
}

/** Vraća jednu lokaciju; prijavljenom korisniku još i my_rating, is_favorite, is_following. */
export async function getLocation(id) {
  const { data } = await api.get(`/api/locations/${id}`)
  return data
}

/** Pravi lokaciju (samo autor). payload je JSON bez slike; slika ide posle, uploadLocationImage. */
export async function createLocation(payload) {
  const { data } = await api.post('/api/locations', payload)
  return data
}

/** Menja lokaciju (samo njen autor). Šalju se sva polja, kao pri kreiranju. */
export async function updateLocation(id, payload) {
  const { data } = await api.put(`/api/locations/${id}`, payload)
  return data
}

export async function deleteLocation(id) {
  await api.delete(`/api/locations/${id}`)
}

/** Šalje sliku lokacije kao multipart (polje "image") i vraća izmenjenu lokaciju. */
export async function uploadLocationImage(id, file) {
  const form = new FormData()
  form.append('image', file)
  const { data } = await api.post(`/api/locations/${id}/image`, form)
  return data
}
