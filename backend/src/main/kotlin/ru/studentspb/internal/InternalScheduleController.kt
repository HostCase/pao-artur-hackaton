package ru.studentspb.internal

import org.springframework.http.ResponseEntity
import org.springframework.web.bind.annotation.*

/**
 * Внутренние эндпоинты для воркеров (VC2).
 * Закрыты от внешней сети через Nginx (location /internal — не проксируется).
 * Доступны только внутри Docker-сети.
 */
@RestController
@RequestMapping("/internal")
class InternalScheduleController {

    /**
     * POST /internal/schedule/upsert
     * Воркер schedule-sync записывает актуальное расписание
     */
    @PostMapping("/schedule/upsert")
    fun upsertSchedule(@RequestBody payload: UpsertSchedulePayload): ResponseEntity<Map<String, Any>> {
        // TODO: сохранить в lessons, сравнить со старым снапшотом, опубликовать diff в Redis pub/sub
        return ResponseEntity.ok(mapOf("inserted" to 0, "updated" to 0))
    }

    /**
     * POST /internal/events/upsert
     * Воркер epsvsh-sync записывает мероприятия
     */
    @PostMapping("/events/upsert")
    fun upsertEvents(@RequestBody payload: UpsertEventsPayload): ResponseEntity<Map<String, Any>> {
        // TODO: upsert в events_research по external_id
        return ResponseEntity.ok(mapOf("inserted" to 0, "updated" to 0))
    }

    /**
     * GET /internal/users/{id}/next-departure
     * Воркер notify-departure проверяет нужно ли слать пуш
     */
    @GetMapping("/users/{id}/next-departure")
    fun getNextDeparture(@PathVariable id: Long): ResponseEntity<NextDepartureResponse> {
        // TODO: найти следующую пару для пользователя, рассчитать departure
        return ResponseEntity.ok(NextDepartureResponse(shouldNotify = false))
    }
}

data class UpsertSchedulePayload(
    val groupNumber: String,
    val weekNum: Int,
    val lessons: List<Any>
)

data class UpsertEventsPayload(
    val events: List<Any>
)

data class NextDepartureResponse(
    val shouldNotify: Boolean,
    val leaveAt: String? = null,
    val firstLesson: String? = null
)
