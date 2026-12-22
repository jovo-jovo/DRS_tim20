// Vrednosti i pravila polja lokacije, ista kao na serveru
// (engine/app/utils/location_validators.py i docs/API.md, poglavlje 4.4).

export const WATER_TYPES = {
  reka: 'Reka',
  jezero: 'Jezero',
  kanal: 'Kanal',
  more: 'More',
  sljunkara: 'Šljunkara',
  ostalo: 'Ostalo',
}

export const DIFFICULTIES = {
  pocetnik: 'Početnik',
  srednji: 'Srednji',
  napredni: 'Napredni',
}

// Dodatne oznake (true/false)
export const FLAGS = {
  night_fishing: 'Noćni ribolov',
  free: 'Besplatno',
  kid_friendly: 'Pogodno za decu',
  permit_required: 'Potrebna dozvola',
}

const MAX_FISH_NAME = 60

/** Prazna forma za novu lokaciju. Sva tekstualna polja su stringovi, kao u <input>. */
export const EMPTY_FORM = {
  name: '',
  latitude: '',
  longitude: '',
  water_type: '',
  target_fish: '',
  season: '',
  time_of_day: '',
  trip_duration: '',
  difficulty: '',
  recommended_anglers: '',
  equipment: '',
  technique: '',
  night_fishing: false,
  free: false,
  kid_friendly: false,
  permit_required: false,
}

/** Lokacija sa servera -> vrednosti forme za izmenu. */
export function locationToForm(location) {
  const form = { ...EMPTY_FORM }
  for (const field of Object.keys(EMPTY_FORM)) {
    const value = location[field]
    if (typeof EMPTY_FORM[field] === 'boolean') form[field] = Boolean(value)
    else if (value !== null && value !== undefined) form[field] = String(value)
  }
  form.target_fish = location.target_fish.join(', ')
  return form
}

/** Naziv vrste riba iz polja "šaran, som" -> ["šaran", "som"], bez praznih i duplikata. */
function parseFish(text) {
  const fish = []
  for (const part of text.split(',')) {
    const name = part.trim()
    if (name && !fish.includes(name)) fish.push(name)
  }
  return fish
}

function parseNumber(text) {
  const value = text.trim().replace(',', '.') // prihvata i decimalni zarez
  return value === '' ? NaN : Number(value)
}

/**
 * Proverava formu pre slanja. Vraća { payload, errors }: payload je JSON za
 * server, a errors poruke po polju (prazan objekat ako je sve ispravno).
 */
export function validateLocationForm(form) {
  const errors = {}

  const name = form.name.trim()
  if (name.length < 3 || name.length > 120) errors.name = 'Naziv mora imati od 3 do 120 znakova'

  const latitude = parseNumber(form.latitude)
  if (!Number.isFinite(latitude) || latitude < -90 || latitude > 90) {
    errors.latitude = 'Geografska širina mora biti broj od -90 do 90'
  }
  const longitude = parseNumber(form.longitude)
  if (!Number.isFinite(longitude) || longitude < -180 || longitude > 180) {
    errors.longitude = 'Geografska dužina mora biti broj od -180 do 180'
  }

  if (!(form.water_type in WATER_TYPES)) errors.water_type = 'Izaberite tip vode'
  if (!(form.difficulty in DIFFICULTIES)) errors.difficulty = 'Izaberite težinu ribolova'

  const targetFish = parseFish(form.target_fish)
  if (targetFish.length === 0) errors.target_fish = 'Unesite bar jednu vrstu ribe'
  else if (targetFish.some((fish) => fish.length > MAX_FISH_NAME)) {
    errors.target_fish = `Naziv vrste može imati najviše ${MAX_FISH_NAME} znakova`
  }

  for (const field of ['season', 'time_of_day', 'trip_duration']) {
    if (form[field].trim().length > 50) errors[field] = 'Najviše 50 znakova'
  }

  let anglers = null
  if (form.recommended_anglers.trim() !== '') {
    anglers = Number(form.recommended_anglers)
    if (!Number.isInteger(anglers) || anglers < 1 || anglers > 50) {
      errors.recommended_anglers = 'Mora biti ceo broj od 1 do 50'
    }
  }

  // Prazan opcioni tekst se šalje kao null
  const optional = (text) => text.trim() || null

  const payload = {
    name,
    latitude,
    longitude,
    water_type: form.water_type,
    target_fish: targetFish,
    season: optional(form.season),
    time_of_day: optional(form.time_of_day),
    trip_duration: optional(form.trip_duration),
    difficulty: form.difficulty,
    recommended_anglers: anglers,
    equipment: optional(form.equipment),
    technique: optional(form.technique),
  }
  for (const flag of Object.keys(FLAGS)) payload[flag] = form[flag]

  return { payload, errors }
}
