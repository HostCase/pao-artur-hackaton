import { useState, FormEvent } from 'react'
import { getNearbyPlaces } from '../api'
import type { PlaceOut } from '../api/types'
import Spinner from '../components/Spinner'
import { mapsUrl } from '../utils/maps'
import {
  IconMapPin, IconMapRoute, IconOpenHours,
  IconPhone, IconPin, IconSearch, IconGraduation, IconBuilding,
  IconWifi, IconCoffee,
} from '../components/AppIcons'

const PRESETS = [
  { label: 'ЛЭТИ (гл.)',    lat: 59.9722, lon: 30.3223, Icon: IconGraduation },
  { label: 'ЛЭТИ 6 корп.', lat: 59.971,  lon: 30.298,  Icon: IconBuilding },
]

type Category = {
  Icon: typeof IconCoffee
  bg: string
  color: string
  accent: string
}

function categorize(rubrics: string | null): Category {
  const r = (rubrics || '').toLowerCase()
  if (r.includes('коворкинг') || r.includes('антикафе')) {
    return { Icon: IconBuilding, bg: 'rgba(66,84,255,.1)', color: 'var(--brand-600)', accent: 'var(--brand-400)' }
  }
  if (r.includes('кафе') || r.includes('кофе') || r.includes('ресторан')) {
    return { Icon: IconCoffee, bg: 'rgba(217,147,18,.12)', color: 'var(--gold-600)', accent: 'var(--gold-500)' }
  }
  return { Icon: IconMapPin, bg: 'var(--bg-soft)', color: 'var(--text-muted)', accent: 'var(--border-strong)' }
}

function PlaceCard({ place }: { place: PlaceOut }) {
  const url = mapsUrl(place.lat, place.lon, place.address, place.title)
  const distanceLabel = place.distance_m == null
    ? null
    : place.distance_m < 1000
      ? `${place.distance_m} м`
      : `${(place.distance_m / 1000).toFixed(1)} км`
  const cat = categorize(place.rubrics)

  return (
    <div className="place-card">
      <div className="place-card-accent" style={{ background: cat.accent }} />
      <div className="place-card-icon" style={{ background: cat.bg, color: cat.color }}>
        <cat.Icon size={20} />
      </div>
      <div className="place-card-body">
        <div className="place-card-header">
          <h3 className="place-card-title">{place.title}</h3>
          <div className="place-card-badges">
            {place.has_wifi && (
              <span className="badge badge-wifi"><IconWifi size={11} /> Wi-Fi</span>
            )}
            {place.rubrics && <span className="event-source">{place.rubrics}</span>}
          </div>
        </div>
        <div className="place-card-meta">
          {place.address && <span><IconMapPin size={12} /> {place.address}</span>}
          {place.schedule && <span><IconOpenHours size={12} /> {place.schedule}</span>}
          {place.phone && <span><IconPhone size={12} /> {place.phone}</span>}
        </div>
      </div>
      <div className="place-card-right">
        {distanceLabel && (
          <div className="place-card-dist">
            <span className="place-dist-val">{distanceLabel}</span>
            <span className="place-dist-key">от точки</span>
          </div>
        )}
        {url && (
          <a href={url} target="_blank" rel="noreferrer" className="btn btn-ghost btn-sm btn-icon" title="Открыть в картах">
            <IconMapRoute size={15} />
          </a>
        )}
      </div>
    </div>
  )
}

export default function PlacesPage() {
  const [lat, setLat] = useState(PRESETS[0].lat)
  const [lon, setLon] = useState(PRESETS[0].lon)
  const [locationLabel, setLocationLabel] = useState(PRESETS[0].label)
  const [isMyLocation, setIsMyLocation] = useState(false)
  const [radius, setRadius] = useState(1.5)
  const [places, setPlaces] = useState<PlaceOut[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [searched, setSearched] = useState(false)

  async function handleSearch(e: FormEvent) {
    e.preventDefault()
    setLoading(true); setError('')
    try {
      setPlaces(await getNearbyPlaces(lat, lon, radius))
      setSearched(true)
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : 'Ошибка поиска')
    } finally {
      setLoading(false)
    }
  }

  function useCurrentLocation() {
    navigator.geolocation.getCurrentPosition(
      (pos) => {
        setLat(pos.coords.latitude)
        setLon(pos.coords.longitude)
        setLocationLabel('Моя геопозиция')
        setIsMyLocation(true)
      },
      () => setError('Геолокация недоступна')
    )
  }

  function applyPreset(preset: typeof PRESETS[0]) {
    setLat(preset.lat); setLon(preset.lon)
    setLocationLabel(preset.label); setIsMyLocation(false)
  }

  const wifiCount = places.filter(p => p.has_wifi).length

  return (
    <div className="page">
      <div className="page-header">
        <div>
          <h2 className="page-title">Места рядом</h2>
          <p className="page-subtitle">Кафе, антикафе и коворкинги</p>
        </div>
      </div>

      <form onSubmit={handleSearch} className="places-form card">
        <div className="places-location-row">
          <span className="places-location-label">
            <IconMapPin size={15} />
            {locationLabel}
          </span>
          <span className="page-subtitle">
            {lat.toFixed(4)}, {lon.toFixed(4)}
          </span>
        </div>
        <div className="field">
          <label>Радиус: {radius} км</label>
          <input
            type="range" min={0.1} max={5} step={0.1}
            value={radius}
            onChange={(e) => setRadius(Number(e.target.value))}
          />
        </div>
        <div className="places-btns">
          <button
            type="button"
            className={`btn btn-ghost ${isMyLocation ? 'btn-ghost-active' : ''}`}
            onClick={useCurrentLocation}
          >
            <IconPin size={15} /> Моя геопозиция
          </button>
          {PRESETS.map((p) => (
            <button
              key={p.label}
              type="button"
              className={`btn btn-ghost ${locationLabel === p.label && !isMyLocation ? 'btn-ghost-active' : ''}`}
              onClick={() => applyPreset(p)}
            >
              <p.Icon size={15} /> {p.label}
            </button>
          ))}
          <button type="submit" className="btn btn-primary" disabled={loading}>
            <IconSearch size={15} /> Найти
          </button>
        </div>
      </form>

      {error && <div className="alert alert-error">{error}</div>}
      {loading && <Spinner />}

      {!loading && searched && places.length > 0 && (
        <div className="places-summary">
          <span>Найдено: <b>{places.length}</b></span>
          {wifiCount > 0 && (
            <span className="places-summary-wifi">
              <IconWifi size={13} /> Wi-Fi: {wifiCount}
            </span>
          )}
        </div>
      )}

      {!loading && searched && places.length === 0 && (
        <div className="empty-state">
          <div style={{ display: 'flex', justifyContent: 'center', marginBottom: 12, opacity: 0.4 }}>
            <IconSearch size={48} />
          </div>
          <p>Ничего не найдено в этом радиусе</p>
        </div>
      )}

      <div className="events-list">
        {places.map((p) => <PlaceCard key={p.external_id} place={p} />)}
      </div>
    </div>
  )
}
