import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { eventsApi } from '../api/events'
import type { Event } from '../types/events'

export default function Career() {
  const qc = useQueryClient()
  const { data, isLoading } = useQuery({
    queryKey: ['events', 'recommended'],
    queryFn: () => eventsApi.getRecommended(20),
  })

  const attendMutation = useMutation({
    mutationFn: ({ id, status }: { id: number; status: 'going' | 'attended' }) =>
      eventsApi.attend(id, { status, role: 'participant', comment: null }),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['events'] })
  })

  if (isLoading) return <div className="text-center py-8">Загружаю мероприятия...</div>

  return (
    <div className="space-y-4">
      <div className="flex justify-between items-center">
        <h2 className="text-xl font-bold">Карьера</h2>
        <button
          onClick={eventsApi.downloadPortfolio}
          className="text-sm text-primary border border-primary rounded-lg px-3 py-1"
        >
          📄 Портфолио PDF
        </button>
      </div>

      {data?.items.length === 0 && (
        <div className="text-center py-12 text-gray-500">
          Мероприятий пока нет. Попробуйте позже.
        </div>
      )}

      <div className="space-y-3">
        {data?.items.map(event => (
          <EventCard
            key={event.id}
            event={event}
            onGoing={() => attendMutation.mutate({ id: event.id, status: 'going' })}
          />
        ))}
      </div>
    </div>
  )
}

function EventCard({ event, onGoing }: { event: Event; onGoing: () => void }) {
  const isUrgent = event.registration?.daysLeft != null && event.registration.daysLeft <= 3
  const isGoing = event.userStatus === 'going' || event.userStatus === 'attended'

  return (
    <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-4">
      <div className="flex justify-between items-start gap-2">
        <div className="flex-1">
          <div className="font-semibold leading-tight">{event.title}</div>
          <div className="text-xs text-gray-500 mt-1">{event.organizer}</div>
          <div className="flex gap-1 flex-wrap mt-2">
            {event.format && <Tag>{event.format}</Tag>}
            {event.type && <Tag>{event.type}</Tag>}
            {event.matchReasons.slice(0, 2).map(r => <Tag key={r} color="blue">{r}</Tag>)}
          </div>
        </div>
        <div className="text-right text-xs text-gray-400 shrink-0">
          {event.startsAt && formatDate(event.startsAt)}
        </div>
      </div>

      <div className="flex justify-between items-center mt-3">
        {isUrgent && event.registration && (
          <span className="text-xs text-danger font-medium">
            ⏰ Осталось {event.registration.daysLeft} дн.
          </span>
        )}
        {!isUrgent && <span />}
        <button
          onClick={onGoing}
          disabled={isGoing}
          className={`text-sm px-3 py-1 rounded-lg ${
            isGoing
              ? 'bg-success/20 text-success'
              : 'bg-primary text-white'
          }`}
        >
          {isGoing ? '✓ Иду' : 'Иду'}
        </button>
      </div>
    </div>
  )
}

function Tag({ children, color = 'gray' }: { children: React.ReactNode; color?: 'gray' | 'blue' }) {
  return (
    <span className={`text-xs px-2 py-0.5 rounded-full ${
      color === 'blue' ? 'bg-primary/10 text-primary' : 'bg-gray-100 text-gray-600'
    }`}>
      {children}
    </span>
  )
}

function formatDate(iso: string) {
  return new Date(iso).toLocaleDateString('ru-RU', { day: 'numeric', month: 'short' })
}
