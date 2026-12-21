import Alert from 'react-bootstrap/Alert'
import Spinner from 'react-bootstrap/Spinner'
import { Navigate, Outlet, useLocation } from 'react-router-dom'
import { useAuth } from '../context/useAuth'

/**
 * Pušta samo prijavljene, a sa roles samo navedene uloge (vidi App.jsx):
 *   <Route element={<ProtectedRoute roles={[ROLE_ADMIN]} />}> ... </Route>
 *
 * Ovo samo krije stranice u pregledaču. Podatke štiti server, koji za svaki
 * zahtev proverava token i ulogu (role_required).
 */
function ProtectedRoute({ roles }) {
  const { user, loading } = useAuth()
  const location = useLocation()

  // Token se još proverava. Bez ovog čekanja bi osvežavanje stranice
  // prijavljenog korisnika prebacilo na Login.
  if (loading) {
    return <Spinner animation="border" role="status" aria-label="Učitavanje" />
  }

  if (!user) {
    // Login iz state.from zna na koju stranicu da vrati korisnika posle prijave
    return <Navigate to="/login" state={{ from: location }} replace />
  }

  if (roles && !roles.includes(user.role)) {
    return <Alert variant="danger">Nemate dozvolu za ovu stranicu.</Alert>
  }

  return <Outlet />
}

export default ProtectedRoute
