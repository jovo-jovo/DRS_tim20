import { useParams } from 'react-router-dom'

// Detalj lokacije: GET /api/locations/<id>
function LocationDetailPage() {
  const { id } = useParams() // iz adrese /locations/:id, uvek string

  return (
    <>
      <h1>Lokacija {id}</h1>
      <p className="text-secondary">Stranica je u izradi.</p>
    </>
  )
}

export default LocationDetailPage
