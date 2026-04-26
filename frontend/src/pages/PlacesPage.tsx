import { useState, FormEvent } from 'react'
import { getNearbyPlaces } from '../api'
import type { PlaceOut } from '../api/types'
import Spinner from '../components/Spinner'
import { mapsUrl } from '../utils/maps'
import {
  IconMapPin, IconMapRoute, IconDistance, IconOpenHours,
  IconPhone, IconPin, IconSearch, IconGraduation, IconBuilding,
} from '../components/AppIcons'

const PRESETS = [
  { label: 'ЛЭТИ (гл.)',    lat: 59.9722, lon: 30.3223, Icon: IconGraduation },
  { label: 'ЛЭТИ 6 корп.', lat: 59.971,  lon: 30.298,  Icon: IconBuilding },
]

function PlaceCard({ place }: { place: PlaceOut }) {
  const url = mapsUrl(place.lat, place.lon, place.address, place.title)
  const distanceLabel = place.distance_m == null
    ? null
    : place.distance_m < 1000
      ? `${place.distance_m} м`
      : `${(place.distance_m / 1000).toFixed(1)} км`

  return (
    <div className="event-card">
      <div className="event-header">
        <div style={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between', gap: 12 }}>
          <h3 className="event-title">{place.title}</h3>
          {url && (
            <a href={url} target="_blank" rel="noreferrer" className="btn btn-ghost btn-sm" style={{ flexShrink: 0 }}>
              <IconMapRoute size={14} /> Карты
            </a>
          )}
        </div>
        <div className="event-meta">
          {distanceLabel && (
            <span><IconDistance size={13} /> {distanceLabel}</span>
          )}
          {place.address && (
            <span><IconMapPin size={13} /> {place.address}</span>
          )}
          {place.schedule && (
            <span><IconOpenHours size={13} /> {place.schedule}</span>
          )}
          {place.phone && (
            <span><IconPhone size={13} /> {place.phone}</span>
          )}
          {place.rubrics && <span className="event-source">{place.rubrics}</span>}
        </div>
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

      {!loading && searched && (
        <p className="page-subtitle" style={{ marginBottom: 12 }}>
          Найдено: {places.length}
        </p>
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
