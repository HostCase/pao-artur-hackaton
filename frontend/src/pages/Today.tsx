import { useQuery } from '@tanstack/react-query'
import { scheduleApi } from '../api/schedule'
import type { Lesson } from '../types/schedule'

export default function Today() {
  const { data, isLoading, error } = useQuery({
    queryKey: ['schedule', 'today'],
    queryFn: scheduleApi.getToday,
    refetchInterval: 60_000,  // обновляем каждую минуту
  })

  if (isLoading) return <div className="text-center py-8">Загружаю расписание...</div>
  if (error) return <div className="text-danger p-4">Не удалось загрузить расписание</div>
  if (!data) return null

  const noLessons = data.lessons.length === 0

  return (
    <div className="space-y-4">
      <h2 className="text-xl font-bold">{formatDate(data.date)}</h2>

      {/* Баннер «когда выходить» */}
      {data.departure && (
        <div className="bg-primary text-white rounded-xl p-4">
          <div className="text-sm opacity-80">Выходи из дома</div>
          <div className="text-3xl font-bold">{data.departure.leaveAt}</div>
          <div className="text-sm mt-1 opacity-80">
            В пути ~{data.departure.durationMin} мин
          </div>
        </div>
      )}

      {noLessons && (
        <div className="text-center py-12 text-gray-500">
          <div className="text-4xl mb-2">🎉</div>
          <div>Пар нет. Хороший день!</div>
        </div>
      )}

      {/* Список пар */}
      <div className="space-y-2">
        {data.lessons.map((lesson, idx) => (
          <LessonCard key={lesson.id} lesson={lesson} index={idx} />
        ))}
      </div>
    </div>
  )
}

function LessonCard({ lesson, index }: { lesson: Lesson; index: number }) {
  return (
    <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-4">
      {lesson.transitionFromPrev && (
        <div className="text-xs text-warning mb-2">
          🚶 Переход {lesson.transitionFromPrev.durationMin} мин
          {lesson.transitionFromPrev.warning && (
            <span className="text-danger ml-1">⚠️ {lesson.transitionFromPrev.warning}</span>
          )}
        </div>
      )}
      <div className="flex justify-between items-start">
        <div>
          <div className="font-semibold">{lesson.subject}</div>
          <div className="text-sm text-gray-500">{lesson.teacher}</div>
          <div className="text-xs text-gray-400 mt-1">
            {lesson.building?.name} · ауд. {lesson.room}
          </div>
        </div>
        <div className="text-right text-sm text-gray-500">
          <div>{lesson.timeStart}</div>
          <div>{lesson.timeEnd}</div>
          {lesson.type && (
            <div className="text-xs mt-1 bg-gray-100 rounded px-1">{lesson.type}</div>
          )}
        </div>
      </div>
    </div>
  )
}

function formatDate(iso: string): string {
  return new Date(iso).toLocaleDateString('ru-RU', {
    weekday: 'long', day: 'numeric', month: 'long'
  })
}
