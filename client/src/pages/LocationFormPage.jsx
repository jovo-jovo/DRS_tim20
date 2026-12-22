import { useEffect, useState } from 'react'
import Alert from 'react-bootstrap/Alert'
import Button from 'react-bootstrap/Button'
import Col from 'react-bootstrap/Col'
import Form from 'react-bootstrap/Form'
import Row from 'react-bootstrap/Row'
import Spinner from 'react-bootstrap/Spinner'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { toast } from 'react-toastify'
import { createLocation, getLocation, updateLocation, uploadLocationImage } from '../api/locations'
import { useAuth } from '../context/useAuth'
import { apiErrorMessage } from '../utils/apiError'
import { imageUrl, IMAGE_TYPES, validateImage } from '../utils/images'
import {
  DIFFICULTIES,
  EMPTY_FORM,
  FLAGS,
  locationToForm,
  validateLocationForm,
  WATER_TYPES,
} from '../utils/locationFields'

// Jedna forma za dve adrese: /locations/new (dodavanje) i /locations/:id/edit (izmena).
// Lokacija se šalje kao JSON, a slika posle toga posebnim zahtevom (docs/API.md, 4.4).
function LocationFormPage() {
  const { id } = useParams() // pri dodavanju ne postoji
  const isEdit = id !== undefined
  const { user } = useAuth()
  const navigate = useNavigate()

  const [form, setForm] = useState(EMPTY_FORM)
  const [imageFile, setImageFile] = useState(null)
  const [currentImage, setCurrentImage] = useState(null) // slika lokacije pri izmeni
  const [errors, setErrors] = useState({})
  const [loadError, setLoadError] = useState(null)
  const [loading, setLoading] = useState(isEdit)
  const [saving, setSaving] = useState(false)

  // Pri izmeni: učitava lokaciju i proverava da li je prijavljeni korisnik njen autor
  useEffect(() => {
    if (!isEdit) return
    let ignore = false
    getLocation(id)
      .then((location) => {
        if (ignore) return
        if (location.author.id !== user.id) {
          setLoadError('Samo autor lokacije može da je menja')
        } else {
          setForm(locationToForm(location))
          setCurrentImage(location.image_url)
        }
      })
      .catch((err) => {
        if (!ignore) {
          setLoadError(err.response?.status === 404 ? 'Lokacija nije pronađena' : apiErrorMessage(err))
        }
      })
      .finally(() => {
        if (!ignore) setLoading(false)
      })
    return () => {
      ignore = true
    }
  }, [id, isEdit, user.id])

  function handleChange(event) {
    const { name, value, type, checked } = event.target
    setForm((prev) => ({ ...prev, [name]: type === 'checkbox' ? checked : value }))
    // Greška polja nestaje čim korisnik počne da ga ispravlja
    setErrors((prev) => ({ ...prev, [name]: undefined }))
  }

  function handleImageChange(event) {
    const file = event.target.files[0] ?? null
    setImageFile(file)
    setErrors((prev) => ({ ...prev, image: file ? (validateImage(file) ?? undefined) : undefined }))
  }

  async function handleSubmit(event) {
    event.preventDefault()

    const { payload, errors: formErrors } = validateLocationForm(form)
    const imageError = imageFile ? validateImage(imageFile) : null
    if (imageError) formErrors.image = imageError
    if (Object.keys(formErrors).length > 0) {
      setErrors(formErrors)
      return
    }

    setSaving(true)
    let saved
    try {
      saved = isEdit ? await updateLocation(id, payload) : await createLocation(payload)
    } catch (err) {
      // 400 sa greškama po polju: prikazuju se pored polja, kao i klijentske
      if (err.response?.data?.fields) setErrors(err.response.data.fields)
      else toast.error(apiErrorMessage(err))
      setSaving(false)
      return
    }

    if (imageFile) {
      try {
        await uploadLocationImage(saved.id, imageFile)
      } catch (err) {
        // Lokacija je već sačuvana; slika se može dodati kasnije kroz izmenu
        toast.warning(`Lokacija je sačuvana, ali slika nije: ${apiErrorMessage(err)}`)
        navigate(`/locations/${saved.id}`)
        return
      }
    }

    toast.success(isEdit ? 'Lokacija je izmenjena' : 'Lokacija je objavljena')
    navigate(`/locations/${saved.id}`)
  }

  if (loading) return <Spinner animation="border" role="status" aria-label="Učitavanje" />
  if (loadError) return <Alert variant="danger">{loadError}</Alert>

  // Zajednička svojstva tekstualnog polja: vrednost, izmena i prikaz greške
  const field = (name) => ({
    name,
    value: form[name],
    onChange: handleChange,
    isInvalid: Boolean(errors[name]),
  })
  const feedback = (name) => <Form.Control.Feedback type="invalid">{errors[name]}</Form.Control.Feedback>

  return (
    <>
      <h1 className="mb-4">{isEdit ? 'Izmena lokacije' : 'Nova lokacija'}</h1>

      {/* noValidate: proveru radimo sami, iste poruke kao na serveru */}
      <Form noValidate onSubmit={handleSubmit}>
        <Form.Group className="mb-3" controlId="name">
          <Form.Label>Naziv lokacije *</Form.Label>
          <Form.Control {...field('name')} placeholder="npr. Dunav kod Banatske Palanke" maxLength={120} />
          {feedback('name')}
        </Form.Group>

        <Row>
          <Form.Group as={Col} md={6} className="mb-3" controlId="latitude">
            <Form.Label>Geografska širina * (od -90 do 90)</Form.Label>
            <Form.Control {...field('latitude')} inputMode="decimal" placeholder="npr. 44.8254" />
            {feedback('latitude')}
          </Form.Group>
          <Form.Group as={Col} md={6} className="mb-3" controlId="longitude">
            <Form.Label>Geografska dužina * (od -180 do 180)</Form.Label>
            <Form.Control {...field('longitude')} inputMode="decimal" placeholder="npr. 21.3437" />
            {feedback('longitude')}
          </Form.Group>
        </Row>

        <Row>
          <Form.Group as={Col} md={6} className="mb-3" controlId="water_type">
            <Form.Label>Tip vode *</Form.Label>
            <Form.Select {...field('water_type')}>
              <option value="">Izaberite...</option>
              {Object.entries(WATER_TYPES).map(([value, label]) => (
                <option key={value} value={value}>
                  {label}
                </option>
              ))}
            </Form.Select>
            {feedback('water_type')}
          </Form.Group>
          <Form.Group as={Col} md={6} className="mb-3" controlId="difficulty">
            <Form.Label>Težina ribolova *</Form.Label>
            <Form.Select {...field('difficulty')}>
              <option value="">Izaberite...</option>
              {Object.entries(DIFFICULTIES).map(([value, label]) => (
                <option key={value} value={value}>
                  {label}
                </option>
              ))}
            </Form.Select>
            {feedback('difficulty')}
          </Form.Group>
        </Row>

        <Form.Group className="mb-3" controlId="target_fish">
          <Form.Label>Ciljna riba * (više vrsta odvojiti zarezom)</Form.Label>
          <Form.Control {...field('target_fish')} placeholder="npr. šaran, som, smuđ" />
          {feedback('target_fish')}
        </Form.Group>

        <Row>
          <Form.Group as={Col} md={4} className="mb-3" controlId="season">
            <Form.Label>Preporučena sezona</Form.Label>
            <Form.Control {...field('season')} placeholder="npr. proleće i jesen" maxLength={50} />
            {feedback('season')}
          </Form.Group>
          <Form.Group as={Col} md={4} className="mb-3" controlId="time_of_day">
            <Form.Label>Doba dana</Form.Label>
            <Form.Control {...field('time_of_day')} placeholder="npr. jutro" maxLength={50} />
            {feedback('time_of_day')}
          </Form.Group>
          <Form.Group as={Col} md={4} className="mb-3" controlId="trip_duration">
            <Form.Label>Trajanje izleta</Form.Label>
            <Form.Control {...field('trip_duration')} placeholder="npr. ceo dan" maxLength={50} />
            {feedback('trip_duration')}
          </Form.Group>
        </Row>

        <Form.Group className="mb-3" controlId="recommended_anglers">
          <Form.Label>Preporučeni broj ribolovaca (od 1 do 50)</Form.Label>
          <Form.Control {...field('recommended_anglers')} type="number" min={1} max={50} step={1} />
          {feedback('recommended_anglers')}
        </Form.Group>

        <Form.Group className="mb-3" controlId="equipment">
          <Form.Label>Oprema i mamci</Form.Label>
          <Form.Control {...field('equipment')} as="textarea" rows={3} />
          {feedback('equipment')}
        </Form.Group>

        <Form.Group className="mb-3" controlId="technique">
          <Form.Label>Koraci / tehnika ribolova</Form.Label>
          <Form.Control {...field('technique')} as="textarea" rows={4} />
          {feedback('technique')}
        </Form.Group>

        <Form.Group className="mb-3">
          <Form.Label>Dodatne oznake</Form.Label>
          <div>
            {Object.entries(FLAGS).map(([flag, label]) => (
              <Form.Check
                key={flag}
                inline
                type="checkbox"
                id={flag}
                name={flag}
                label={label}
                checked={form[flag]}
                onChange={handleChange}
              />
            ))}
          </div>
        </Form.Group>

        <Form.Group className="mb-4" controlId="image">
          <Form.Label>Slika lokacije (jpg, png, webp ili gif, najviše 5 MB)</Form.Label>
          {currentImage && !imageFile && (
            <div className="mb-2">
              <img src={imageUrl(currentImage)} alt="Trenutna slika" height={120} className="rounded" />
              <Form.Text className="d-block">Izaberite novu sliku samo ako želite da zamenite ovu.</Form.Text>
            </div>
          )}
          <Form.Control
            type="file"
            accept={IMAGE_TYPES.join(',')}
            onChange={handleImageChange}
            isInvalid={Boolean(errors.image)}
          />
          {feedback('image')}
        </Form.Group>

        <div className="d-flex gap-2">
          <Button type="submit" disabled={saving}>
            {saving ? 'Čuvanje...' : isEdit ? 'Sačuvaj izmene' : 'Objavi lokaciju'}
          </Button>
          <Button as={Link} to={isEdit ? `/locations/${id}` : '/locations'} variant="outline-secondary">
            Odustani
          </Button>
        </div>
      </Form>
    </>
  )
}

export default LocationFormPage
