import { useEffect, useState } from 'react'
import Alert from 'react-bootstrap/Alert'
import Badge from 'react-bootstrap/Badge'
import Button from 'react-bootstrap/Button'
import Card from 'react-bootstrap/Card'
import Col from 'react-bootstrap/Col'
import Row from 'react-bootstrap/Row'
import Spinner from 'react-bootstrap/Spinner'
import { Link } from 'react-router-dom'
import { getLocations } from '../api/locations'
import { useAuth } from '../context/useAuth'
import { apiErrorMessage } from '../utils/apiError'
import { imageUrl } from '../utils/images'
import { DIFFICULTIES, WATER_TYPES } from '../utils/locationFields'
import { ROLE_AUTHOR } from '../utils/roles'

// Lista svih lokacija: GET /api/locations
function LocationsPage() {
  const { user } = useAuth()
  const [locations, setLocations] = useState(null) // null dok se učitava
  const [error, setError] = useState(null)

  useEffect(() => {
    let ignore = false // true kad se stranica napusti pre nego što odgovor stigne
    getLocations()
      .then((data) => {
        if (!ignore) setLocations(data)
      })
      .catch((err) => {
        if (!ignore) setError(apiErrorMessage(err))
      })
    return () => {
      ignore = true
    }
  }, [])

  return (
    <>
      <div className="d-flex justify-content-between align-items-center mb-3">
        <h1 className="mb-0">Lokacije</h1>
        {user?.role === ROLE_AUTHOR && (
          <Button as={Link} to="/locations/new">
            Nova lokacija
          </Button>
        )}
      </div>

      {error && <Alert variant="danger">{error}</Alert>}

      {!error && locations === null && (
        <Spinner animation="border" role="status" aria-label="Učitavanje" />
      )}

      {locations?.length === 0 && <p className="text-secondary">Još nema objavljenih lokacija.</p>}

      {locations?.length > 0 && (
        <Row xs={1} md={2} lg={3} className="g-4">
          {locations.map((location) => (
            <Col key={location.id}>
              <LocationCard location={location} />
            </Col>
          ))}
        </Row>
      )}
    </>
  )
}

function LocationCard({ location }) {
  const image = imageUrl(location.image_url)

  return (
    <Card className="h-100">
      {image && (
        <Card.Img variant="top" src={image} alt={location.name} className="location-card-image" />
      )}
      <Card.Body>
        <Card.Title>
          {/* stretched-link: cela kartica vodi na detalj lokacije */}
          <Link to={`/locations/${location.id}`} className="stretched-link text-decoration-none">
            {location.name}
          </Link>
        </Card.Title>
        <div className="mb-2">
          <Badge bg="primary" className="me-1">
            {WATER_TYPES[location.water_type] ?? location.water_type}
          </Badge>
          <Badge bg="secondary">{DIFFICULTIES[location.difficulty]}</Badge>
        </div>
        <Card.Text className="text-secondary mb-1">{location.target_fish.join(', ')}</Card.Text>
        <Card.Text className="small mb-0">
          {location.average_rating !== null
            ? `Ocena ${location.average_rating} (${location.ratings_count})`
            : 'Još nema ocena'}
        </Card.Text>
      </Card.Body>
      <Card.Footer className="small text-secondary">
        Autor: {location.author.first_name} {location.author.last_name}
      </Card.Footer>
    </Card>
  )
}

export default LocationsPage
