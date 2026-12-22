import { useEffect, useState } from 'react'
import Alert from 'react-bootstrap/Alert'
import Badge from 'react-bootstrap/Badge'
import Button from 'react-bootstrap/Button'
import Card from 'react-bootstrap/Card'
import Col from 'react-bootstrap/Col'
import Image from 'react-bootstrap/Image'
import Modal from 'react-bootstrap/Modal'
import Row from 'react-bootstrap/Row'
import Spinner from 'react-bootstrap/Spinner'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { toast } from 'react-toastify'
import { deleteLocation, getLocation } from '../api/locations'
import { useAuth } from '../context/useAuth'
import { apiErrorMessage } from '../utils/apiError'
import { imageUrl } from '../utils/images'
import { DIFFICULTIES, FLAGS, WATER_TYPES } from '../utils/locationFields'

// Detalj lokacije: GET /api/locations/<id>
function LocationDetailPage() {
  const { id } = useParams() // iz adrese /locations/:id, uvek string
  const { user } = useAuth()
  const navigate = useNavigate()

  const [location, setLocation] = useState(null) // null dok se učitava
  const [error, setError] = useState(null)
  const [confirmDelete, setConfirmDelete] = useState(false)
  const [deleting, setDeleting] = useState(false)

  // Ponovo se učitava i kad se korisnik prijavi ili odjavi, jer prijavljeni
  // dobija i svoje podatke (my_rating, is_favorite, is_following)
  const userId = user?.id
  useEffect(() => {
    let ignore = false
    getLocation(id)
      .then((data) => {
        if (!ignore) {
          setLocation(data)
          setError(null)
        }
      })
      .catch((err) => {
        if (!ignore) {
          setError(err.response?.status === 404 ? 'Lokacija nije pronađena' : apiErrorMessage(err))
        }
      })
    return () => {
      ignore = true
    }
  }, [id, userId])

  async function handleDelete() {
    setDeleting(true)
    try {
      await deleteLocation(id)
      toast.success('Lokacija je obrisana')
      navigate('/locations')
    } catch (err) {
      toast.error(apiErrorMessage(err))
      setDeleting(false)
      setConfirmDelete(false)
    }
  }

  if (error) return <Alert variant="danger">{error}</Alert>
  if (!location) return <Spinner animation="border" role="status" aria-label="Učitavanje" />

  // Izmenu i brisanje vidi samo autor lokacije (server to svakako proverava)
  const isOwner = userId === location.author.id
  const image = imageUrl(location.image_url)
  const flags = Object.entries(FLAGS).filter(([flag]) => location[flag])

  return (
    <>
      <div className="d-flex flex-wrap justify-content-between align-items-start gap-2 mb-3">
        <div>
          <h1 className="mb-1">{location.name}</h1>
          <div className="text-secondary">
            Autor: {location.author.first_name} {location.author.last_name}
            {' · '}
            {location.average_rating !== null
              ? `Ocena ${location.average_rating} (${location.ratings_count})`
              : 'Još nema ocena'}
          </div>
        </div>
        {isOwner && (
          <div className="d-flex gap-2">
            <Button as={Link} to={`/locations/${location.id}/edit`} variant="outline-primary">
              Izmeni
            </Button>
            <Button variant="outline-danger" onClick={() => setConfirmDelete(true)}>
              Obriši
            </Button>
          </div>
        )}
      </div>

      {image && (
        <Image src={image} alt={location.name} fluid rounded className="location-detail-image w-100 mb-4" />
      )}

      <Row className="g-4 mb-4">
        <Col md={6}>
          <Card className="h-100">
            <Card.Body>
              <Card.Title>Osnovni podaci</Card.Title>
              <dl className="row mb-0">
                <Detail label="Tip vode" value={WATER_TYPES[location.water_type] ?? location.water_type} />
                <Detail label="Ciljna riba" value={location.target_fish.join(', ')} />
                <Detail label="Težina" value={DIFFICULTIES[location.difficulty]} />
                <Detail label="Sezona" value={location.season} />
                <Detail label="Doba dana" value={location.time_of_day} />
                <Detail label="Trajanje izleta" value={location.trip_duration} />
                <Detail label="Broj ribolovaca" value={location.recommended_anglers} />
                <Detail label="Koordinate" value={`${location.latitude}, ${location.longitude}`} />
              </dl>
              {flags.length > 0 && (
                <div className="mt-2">
                  {flags.map(([flag, label]) => (
                    <Badge key={flag} bg="info" text="dark" className="me-1">
                      {label}
                    </Badge>
                  ))}
                </div>
              )}
            </Card.Body>
          </Card>
        </Col>
        <Col md={6}>
          <Card className="h-100">
            <Card.Body>
              <Card.Title>Oprema i mamci</Card.Title>
              <Card.Text className="text-pre-line">{location.equipment || 'Nije navedeno'}</Card.Text>
              <Card.Title>Koraci i tehnika</Card.Title>
              <Card.Text className="text-pre-line mb-0">{location.technique || 'Nije navedeno'}</Card.Text>
            </Card.Body>
          </Card>
        </Col>
      </Row>

      {/* Mesto za prognozu (Tamara): <ForecastPanel locationId={location.id} /> */}
      <Card className="mb-4">
        <Card.Body>
          <Card.Title>Prognoza za ribolov</Card.Title>
          <Card.Text className="text-secondary mb-0">Prognoza će biti prikazana ovde.</Card.Text>
        </Card.Body>
      </Card>

      {/* Mesto za dnevnik ulova (Tamara, posle KT): <CatchList locationId={location.id} /> */}

      <Modal show={confirmDelete} onHide={() => setConfirmDelete(false)} centered>
        <Modal.Header closeButton>
          <Modal.Title>Brisanje lokacije</Modal.Title>
        </Modal.Header>
        <Modal.Body>
          Da li sigurno želite da obrišete lokaciju „{location.name}“? Brišu se i njene ocene,
          komentari i ulovi.
        </Modal.Body>
        <Modal.Footer>
          <Button variant="secondary" onClick={() => setConfirmDelete(false)} disabled={deleting}>
            Odustani
          </Button>
          <Button variant="danger" onClick={handleDelete} disabled={deleting}>
            {deleting ? 'Brisanje...' : 'Obriši'}
          </Button>
        </Modal.Footer>
      </Modal>
    </>
  )
}

/** Jedan red "naziv: vrednost"; prazna opciona polja se ne prikazuju. */
function Detail({ label, value }) {
  if (value === null || value === undefined || value === '') return null
  return (
    <>
      <dt className="col-sm-5">{label}</dt>
      <dd className="col-sm-7">{value}</dd>
    </>
  )
}

export default LocationDetailPage
