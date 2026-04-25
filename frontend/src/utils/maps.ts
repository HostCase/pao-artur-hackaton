export function mapsUrl(
  lat?: number | null,
  lon?: number | null,
  address?: string | null,
  name?: string | null,
): string | null {
  const query = name || address
  if (query && lat && lon) {
    // Search by name near coordinates — opens organization card with ratings/reviews
    return `https://yandex.ru/maps/?text=${encodeURIComponent(query)}&ll=${lon},${lat}&z=17`
  }
  if (lat && lon) {
    return `https://yandex.ru/maps/?ll=${lon},${lat}&z=17&pt=${lon},${lat}`
  }
  if (address) {
    return `https://yandex.ru/maps/?text=${encodeURIComponent(address)}`
  }
  return null
}
