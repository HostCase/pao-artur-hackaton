package ru.studentspb.api.events

import org.springframework.stereotype.Service
import ru.studentspb.api.events.dto.*

@Service
class EventsService {

    fun getRecommended(userId: Long, limit: Int): RecommendedEventsResponse {
        // TODO:
        // 1. Получить профиль студента (группа, компетенции, дисциплины)
        // 2. Получить все events_research из БД
        // 3. Прогнать через scorer
        // 4. Отсортировать по score desc, взять limit
        return RecommendedEventsResponse(items = emptyList(), total = 0)
    }

    fun getById(id: Long): EventDto? {
        // TODO: найти в events_research по id, смапить в EventDto
        return null
    }

    fun recordAttendance(userId: Long, eventId: Long, request: AttendRequest) {
        // TODO: upsert в user_events
    }

    fun generatePortfolioPdf(userId: Long): ByteArray {
        // TODO: достать user_events с status=attended для userId
        // Собрать PDF через OpenPDF:
        // - Шапка: ФИО, группа, специальность
        // - Таблица: дата | название | организатор | роль
        return ByteArray(0)  // заглушка
    }

    /**
     * Алгоритм скоринга релевантности события для профиля студента.
     * Вызывается при формировании рекомендаций.
     *
     * @param eventText склеенный текст события (title + cypher + organizer)
     * @param keywords список ключевых слов из профиля с весами
     * @return оценка релевантности 0.0–10.0
     */
    fun scoreEvent(eventText: String, keywords: List<Keyword>): Double {
        var matches = 0.0
        val lowerText = eventText.lowercase()
        keywords.forEach { kw ->
            if (lowerText.contains(kw.value.lowercase())) {
                matches += kw.weight
            }
        }
        return minOf(matches, 10.0)
    }
}

data class Keyword(val value: String, val weight: Double)
