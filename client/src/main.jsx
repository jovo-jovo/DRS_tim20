import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter } from 'react-router-dom'
// Bootstrap ide pre index.css, da naši stilovi mogu da ga dopune ili promene
import 'bootstrap/dist/css/bootstrap.min.css'
import App from './App.jsx'
import { AuthProvider } from './context/AuthContext.jsx'
import './index.css'

// Ulazna tačka: React crta komponentu App u <div id="root"> iz index.html
createRoot(document.getElementById('root')).render(
  <StrictMode>
    {/* BrowserRouter prati adresu u pregledaču; po njoj App bira stranicu */}
    <BrowserRouter>
      {/* Sve unutar AuthProvider-a može da pozove useAuth() */}
      <AuthProvider>
        <App />
      </AuthProvider>
    </BrowserRouter>
  </StrictMode>,
)
