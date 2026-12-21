import Container from 'react-bootstrap/Container'
import { ToastContainer } from 'react-toastify'

function App() {
  return (
    <>
      <Container as="main" className="py-4">
        <h1>Ribolovne lokacije</h1>
        <p className="text-secondary">Platforma za razmenu ribolovnih lokacija i ulova.</p>
      </Container>

      {/* Jedan ToastContainer za celu aplikaciju. Obaveštenje se šalje iz bilo koje
          komponente: import { toast } from 'react-toastify', pa toast.success('...') */}
      <ToastContainer position="top-right" autoClose={4000} />
    </>
  )
}

export default App
