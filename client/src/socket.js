import { io } from 'socket.io-client'
import { API_URL, TOKEN_KEY } from './api/axios'

/**
 * Jedna Socket.IO konekcija za celu aplikaciju. Povezuje je i prekida
 * AuthContext, a komponente samo slušaju događaje:
 *
 *   useEffect(() => {
 *     const onNewCatch = (data) => { ... }
 *     socket.on('catch:new', onNewCatch)
 *     return () => socket.off('catch:new', onNewCatch)
 *   }, [])
 */
export const socket = io(API_URL, {
  // Server prima samo prijavljene, pa se ne povezujemo odmah pri učitavanju
  autoConnect: false,
  // Funkcija, a ne gotova vrednost: poziva se pri svakom povezivanju, pa i
  // posle prekida mreže server dobija trenutni token
  auth: (callback) => callback({ token: localStorage.getItem(TOKEN_KEY) }),
})
