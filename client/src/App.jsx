import { Navigate, Route, Routes } from 'react-router-dom'
import { ToastContainer } from 'react-toastify'
import Layout from './components/Layout'
import AdminPage from './pages/AdminPage'
import LocationDetailPage from './pages/LocationDetailPage'
import LocationFormPage from './pages/LocationFormPage'
import LocationsPage from './pages/LocationsPage'
import LoginPage from './pages/LoginPage'
import MyCatchesPage from './pages/MyCatchesPage'
import NotFoundPage from './pages/NotFoundPage'
import ProfilePage from './pages/ProfilePage'
import RegisterPage from './pages/RegisterPage'
import ProtectedRoute from './routes/ProtectedRoute'
import { ROLE_ADMIN, ROLE_AUTHOR, ROLE_FISHER } from './utils/roles'

function App() {
  return (
    <>
      <Routes>
        {/* Sve stranice su unutar Layout-a, pa imaju navbar */}
        <Route element={<Layout />}>
          {/* Javne stranice */}
          <Route path="/" element={<Navigate to="/locations" replace />} />
          <Route path="/locations" element={<LocationsPage />} />
          <Route path="/locations/:id" element={<LocationDetailPage />} />
          <Route path="/login" element={<LoginPage />} />
          <Route path="/register" element={<RegisterPage />} />

          {/* Svi prijavljeni */}
          <Route element={<ProtectedRoute />}>
            <Route path="/profile" element={<ProfilePage />} />
          </Route>

          {/* Ribolovac i autor */}
          <Route element={<ProtectedRoute roles={[ROLE_FISHER, ROLE_AUTHOR]} />}>
            <Route path="/my-catches" element={<MyCatchesPage />} />
          </Route>

          {/* Samo autor */}
          <Route element={<ProtectedRoute roles={[ROLE_AUTHOR]} />}>
            <Route path="/locations/new" element={<LocationFormPage />} />
            <Route path="/locations/:id/edit" element={<LocationFormPage />} />
          </Route>

          {/* Samo admin */}
          <Route element={<ProtectedRoute roles={[ROLE_ADMIN]} />}>
            <Route path="/admin" element={<AdminPage />} />
          </Route>

          <Route path="*" element={<NotFoundPage />} />
        </Route>
      </Routes>

      {/* Jedan ToastContainer za celu aplikaciju. Obaveštenje se šalje iz bilo koje
          komponente: import { toast } from 'react-toastify', pa toast.success('...') */}
      <ToastContainer position="top-right" autoClose={4000} />
    </>
  )
}

export default App
