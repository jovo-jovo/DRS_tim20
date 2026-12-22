import { useEffect, useState } from 'react'
import Alert from 'react-bootstrap/Alert'
import Badge from 'react-bootstrap/Badge'
import Card from 'react-bootstrap/Card'
import Spinner from 'react-bootstrap/Spinner'
import Table from 'react-bootstrap/Table'
import { getForecast } from '../api/forecast'
import { apiErrorMessage } from '../utils/apiError'

// Boja i tekst za svaku kategoriju ocene (engine/app/services/fishing_score.py)
const CATEGORIES = {
  povoljni: { variant: 'success', label: 'Povoljni uslovi' },
  umjereni: { variant: 'warning', label: 'Umereni uslovi' },
  nepovoljni: { variant: 'danger', label: 'Nepovoljni uslovi' },
}

// Strane sveta, svaka pokriva 45°: 0° je sever, 90° istok...
const DIRECTIONS = ['S', 'SI', 'I', 'JI', 'J', 'JZ', 'Z', 'SZ']

/** Pravac vetra u stepenima pretvara u oznaku, npr. 270 -> "Z". */
function windDirection(degrees) {
  if (degrees == null) return ''
  return DIRECTIONS[Math.round(degrees / 45) % 8]
}

/** "2026-12-22" -> "uto 22.12." */
function formatDate(isoDate) {
  return new Date(isoDate).toLocaleDateString('sr-Latn', {
    weekday: 'short',
    day: 'numeric',
    month: 'numeric',
  })
}

function CategoryBadge({ category, score }) {
  const info = CATEGORIES[category]
  if (!info) return null
  return (
    <Badge bg={info.variant} text={info.variant === 'warning' ? 'dark' : undefined}>
      {score} · {info.label}
    </Badge>
  )
}

/**
 * Prognoza za ribolov na stranici lokacije.
 * Ako prognoza ne može da se učita, prikazuje se samo poruka,
 * a ostatak stranice radi normalno.
 */
function ForecastPanel({ locationId }) {
  const [forecast, setForecast] = useState(null) // null dok se učitava
  const [error, setError] = useState(null)

  useEffect(() => {
    let ignore = false
    getForecast(locationId)
      .then((data) => {
        if (!ignore) {
          setForecast(data)
          setError(null)
        }
      })
      .catch((err) => {
        // 503 nosi poruku "Prognoza trenutno nije dostupna"
        if (!ignore) setError(apiErrorMessage(err))
      })
    return () => {
      ignore = true
    }
  }, [locationId])

  return (
    <Card className="mb-4">
      <Card.Body>
        <Card.Title>Prognoza za ribolov</Card.Title>

        {error && <Alert variant="secondary" className="mb-0">{error}</Alert>}

        {!error && !forecast && (
          <Spinner animation="border" size="sm" role="status" aria-label="Učitavanje prognoze" />
        )}

        {forecast && (
          <>
            {forecast.stale && (
              <Alert variant="warning" className="py-2">
                Podaci možda nisu aktuelni (vremenski servis trenutno nije dostupan).
              </Alert>
            )}

            <div className="mb-2 fs-5">
              <CategoryBadge category={forecast.category} score={forecast.score} />
            </div>
            <p className="mb-3">{forecast.recommendation}</p>

            <p className="mb-3">
              <strong>Sada:</strong> {forecast.current.temperature_c} °C · vetar{' '}
              {forecast.current.wind_speed_kmh} km/h {windDirection(forecast.current.wind_direction_deg)} ·
              pritisak {forecast.current.pressure_hpa} hPa
            </p>

            <Table size="sm" responsive className="mb-2">
              <thead>
                <tr>
                  <th>Dan</th>
                  <th>Temperatura</th>
                  <th>Vetar</th>
                  <th>Pritisak</th>
                  <th>Ocena</th>
                </tr>
              </thead>
              <tbody>
                {forecast.days.map((day) => (
                  <tr key={day.date}>
                    <td>{formatDate(day.date)}</td>
                    <td>
                      {day.temp_min_c} do {day.temp_max_c} °C
                    </td>
                    <td>
                      do {day.wind_speed_max_kmh} km/h {windDirection(day.wind_direction_deg)}
                    </td>
                    <td>{day.pressure_hpa ?? '-'} hPa</td>
                    <td>
                      <CategoryBadge category={day.category} score={day.score} />
                    </td>
                  </tr>
                ))}
              </tbody>
            </Table>

            <small className="text-secondary">
              Izvor: Open-Meteo · ažurirano {new Date(forecast.fetched_at).toLocaleString('sr-Latn')}
            </small>
          </>
        )}
      </Card.Body>
    </Card>
  )
}

export default ForecastPanel
