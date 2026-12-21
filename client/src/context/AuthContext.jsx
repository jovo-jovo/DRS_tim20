import { useEffect, useState } from 'react'
import { toast } from 'react-toastify'
import * as authApi from '../api/auth'
import { setOnUnauthorized, TOKEN_KEY } from '../api/axios'
import { socket } from '../socket'
import { AuthContext } from './useAuth'

/**
 * Čuva podatke o prijavljenom korisniku i deli ih celoj aplikaciji:
 *   user    - korisnik sa servera, ili null ako niko nije prijavljen
 *   token   - JWT, ili null
 *   loading - true dok se pri pokretanju proverava sačuvani token
 */
export function AuthProvider({ children }) {
  // Token iz localStorage: prijava ostaje i posle osvežavanja stranice
  const [token, setToken] = useState(() => localStorage.getItem(TOKEN_KEY))
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(token !== null)

  function clearSession() {
    localStorage.removeItem(TOKEN_KEY)
    setToken(null)
    setUser(null)
  }

  // Kad server odbije token (401), sesija se briše i korisnik vidi razlog
  useEffect(() => {
    setOnUnauthorized((message) => {
      clearSession()
      toast.info(message ?? 'Prijavite se ponovo')
    })
    return () => setOnUnauthorized(null)
  }, [])

  // Pri pokretanju: sačuvan token je možda istekao, pa pitamo server čiji je
  useEffect(() => {
    if (!localStorage.getItem(TOKEN_KEY)) return

    let ignore = false // true kad se komponenta ukloni pre nego što odgovor stigne
    authApi
      .getMe()
      .then((me) => {
        if (!ignore) setUser(me)
      })
      .catch((error) => {
        // 401 je već obradio interceptor. Ostale greške (npr. server ne radi)
        // ne znače da je token loš, pa ga čuvamo za sledeće učitavanje.
        if (!ignore && error.response?.status !== 401) {
          toast.error('Server trenutno nije dostupan')
        }
      })
      .finally(() => {
        if (!ignore) setLoading(false)
      })
    return () => {
      ignore = true
    }
  }, [])

  // Socket.IO konekcija postoji samo dok je korisnik prijavljen. Vezana je za id
  // i token, a ne za ceo user, da je izmena profila ne bi prekidala.
  const userId = user?.id
  useEffect(() => {
    if (!userId || !token) return
    socket.connect()
    return () => socket.disconnect() // pri odjavi, isteku sesije ili novoj prijavi
  }, [userId, token])

  /** Ako prijava ne uspe, greška ide pozivaocu (stranica Login je prikazuje). */
  async function login(email, password) {
    const data = await authApi.login(email, password)
    localStorage.setItem(TOKEN_KEY, data.access_token)
    setToken(data.access_token)
    setUser(data.user)
    return data.user
  }

  async function logout() {
    try {
      await authApi.logout()
    } catch {
      // I ako server nije dostupan, korisnik se odjavljuje na ovom uređaju
    }
    clearSession()
  }

  return (
    <AuthContext value={{ user, token, loading, login, logout }}>{children}</AuthContext>
  )
}
