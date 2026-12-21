import { useParams } from 'react-router-dom'

// Jedna forma za dve adrese: /locations/new (dodavanje) i /locations/:id/edit (izmena)
function LocationFormPage() {
  const { id } = useParams() // pri dodavanju ne postoji

  return (
    <>
      <h1>{id ? 'Izmena lokacije' : 'Nova lokacija'}</h1>
      <p className="text-secondary">Stranica je u izradi.</p>
    </>
  )
}

export default LocationFormPage
