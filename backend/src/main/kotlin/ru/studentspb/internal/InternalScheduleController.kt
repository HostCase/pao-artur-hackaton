package ru.studentspb.internal

import org.springframework.http.ResponseEntity
import org.springframework.web.bind.annotation.*

/**
 * Внутренние эндпоинты для воркеров VC2.
 * Должны быть закрыты от внешней сети через Nginx (location /internal — не проксируется).
 */
@RestController
@RequestMapping("/internal")
class InternalScheduleController {

    @PostMapping("/schedule/upsert")
    fun upsertSchedule(@RequestBody payload: UpsertSchedulePayload): ResponseEntity<Map<String, Any>> {
        // TODO: сохранить в lessons, сравнить со снапшотом, опубликовать diff в Redis pub/sub
        return ResponseEntity.ok(mapOf("inserted" to 0, "updated" to 0))
    }

    @PostMapping("/events/upsert")
    fun upsertEvents(@RequestBody payload: UpsertEventsPayload): ResponseEntity<Map<String, Any>> {
        // TODO: upsert в events_research по external_id
        return ResponseEntity.ok(mapOf("inserted" to 0, "updated" to 0))
    }

    @GetMapping("/users/{id}/next-departure")
    fun getNextDeparture(@PathVariable id: Long): ResponseEntity<NextDepartureResponse> {
        // TODO: найти следующую пару, рассчитать departure через RoutingService
        return ResponseEntity.ok(NextDepartureResponse(shouldNotify = false))
    }
}

data class UpsertSchedulePayload(val groupNumber: String, val weekNum: Int, val lessons: List<Any>)
data class UpsertEventsPayload(val events: List<Any>)
data class NextDepartureResponse(val shouldNotify: Boolean, val leaveAt: String? = null, val firstLesson: String? = null)
