import { API_URL } from '../api/axios'

// Ista pravila kao na serveru (engine/app/services/storage.py)
export const IMAGE_TYPES = ['image/jpeg', 'image/png', 'image/webp', 'image/gif']
export const MAX_IMAGE_BYTES = 5 * 1024 * 1024

/**
 * Server vraća relativan URL slike (npr. "/uploads/ab12.jpg"), pa mu se dodaje
 * adresa engine-a. Pun URL (npr. Cloudinary posle deployment-a) ostaje kakav jeste.
 */
export function imageUrl(url) {
  if (!url) return null
  return url.startsWith('/') ? `${API_URL}${url}` : url
}

/** Vraća poruku greške za izabranu sliku, ili null ako je slika u redu. */
export function validateImage(file) {
  if (!IMAGE_TYPES.includes(file.type)) return 'Dozvoljeni formati slike: jpg, jpeg, png, webp, gif'
  if (file.size > MAX_IMAGE_BYTES) return 'Slika može imati najviše 5 MB'
  return null
}
