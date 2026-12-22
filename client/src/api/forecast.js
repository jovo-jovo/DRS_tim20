import api from './axios'

// Poziv API-ja prognoze (engine/app/api/forecast.py). Vraća samo telo odgovora.

/** Prognoza i ocena povoljnosti za lokaciju (javno, bez prijave). */
export async function getForecast(locationId) {
  const { data } = await api.get(`/api/locations/${locationId}/forecast`)
  return data
}
