import { useState, FormEvent } from 'react'
import { getNearbyPlaces } from '../api'
import type { PlaceOut } from '../api/types'
import Spinner from '../components/Spinner'
import { mapsUrl } from '../utils/maps'

const LETI = { lat: 59.9722, lon: 30.3223 }

function PlaceCard({ place }: { place: PlaceOut }) {
  const url = mapsUrl(place.lat, place.lon, place.address, place.title)
  return (
    <div className="event-card">
      <div className="event-header">
        <div style={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between', gap: 12 }}>
          <h3 className="event-title">{place.title}</h3>
          {url && (
            <a href={url} target="_blank" rel="noreferrer" className="btn btn-ghost btn-sm" style={{ flexShrink: 0 }}>
              🗺 Карты
            </a>
          )}
        </div>
        <div className="event-meta">
          {place.address && <span>📍 {place.address}</span>}
          {place.schedule && <span>🕐 {place.schedule}</span>}
          {place.phone && <span>📞 {place.phone}</span>}
          {place.rubrics && <span className="event-source">{place.rubrics}</span>}
        </div>
      </div>
    </div>
  )
}

export default function PlacesPage() {
  const [lat, setLat] = useState(LETI.lat)
  const [lon, setLon] = useState(LETI.lon)
  const [radius, setRadius] = useState(1.5)
  const [places, setPlaces] = useState<PlaceOut[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [searched, setSearched] = useState(false)

  async function handleSearch(e: FormEvent) {
    e.preventDefault()
    setLoading(true)
    setError('')
    try {
      const result = await getNearbyPlaces(lat, lon, radius)
      setPlaces(result)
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
      },
      () => setError('Геолокация недоступна')
    )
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
        <div className="places-coords">
          <div className="field">
            <label>Широта</label>
            <input
              type="number"
              step="0.0001"
              value={lat}
              onChange={(e) => setLat(Number(e.target.value))}
              required
            />
          </div>
          <div className="field">
            <label>Долгота</label>
            <input
              type="number"
              step="0.0001"
              value={lon}
              onChange={(e) => setLon(Number(e.target.value))}
              required
            />
          </div>
          <div className="field">
            <label>Радиус: {radius} км</label>
            <input
              type="range"
              min={0.1}
              max={5}
              step={0.1}
              value={radius}
              onChange={(e) => setRadius(Number(e.target.value))}
            />
          </div>
        </div>
        <div className="places-btns">
          <button type="button" className="btn btn-ghost" onClick={useCurrentLocation}>
            📌 Моя геопозиция
          </button>
          <button type="button" className="btn btn-ghost" onClick={() => { setLat(LETI.lat); setLon(LETI.lon) }}>
            🎓 ЛЭТИ
          </button>
          <button type="submit" className="btn btn-primary" disabled={loading}>
            Найти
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
          <div style={{ fontSize: 48 }}>🔍</div>
          <p>Ничего не найдено в этом радиусе</p>
        </div>
      )}

      <div className="events-list">
        {places.map((p) => <PlaceCard key={p.external_id} place={p} />)}
      </div>
    </div>
  )
}
