import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
// Bootstrap ide pre index.css, da naši stilovi mogu da ga dopune ili promene
import 'bootstrap/dist/css/bootstrap.min.css'
import App from './App.jsx'
import './index.css'

// Ulazna tačka: React crta komponentu App u <div id="root"> iz index.html
createRoot(document.getElementById('root')).render(
  <StrictMode>
    <App />
  </StrictMode>,
)
