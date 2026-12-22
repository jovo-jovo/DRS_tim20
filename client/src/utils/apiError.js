/**
 * Poruka za korisnika iz greške axios zahteva. Server uvek šalje {"error": "..."};
 * ako odgovora nema, server nije dostupan.
 */
export function apiErrorMessage(error) {
  if (!error.response) return 'Server trenutno nije dostupan'
  return error.response.data?.error ?? 'Došlo je do greške'
}
