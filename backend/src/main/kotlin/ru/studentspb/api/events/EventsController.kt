package ru.studentspb.api.events

import org.springframework.http.HttpHeaders
import org.springframework.http.MediaType
import org.springframework.http.ResponseEntity
import org.springframework.web.bind.annotation.*
import ru.studentspb.api.events.dto.*

@RestController
@RequestMapping("/api/v1/events")
class EventsController(
    private val eventsService: EventsService
) {

    /**
     * GET /api/v1/events/recommended?limit=20
     * Топ-N релевантных мероприятий для пользователя
     */
    @GetMapping("/recommended")
    fun getRecommended(
        @RequestParam(defaultValue = "20") limit: Int
    ): ResponseEntity<RecommendedEventsResponse> {
        // TODO: взять userId из JWT
        val userId = 1L
        return ResponseEntity.ok(eventsService.getRecommended(userId, limit))
    }

    /**
     * GET /api/v1/events/{id}
     * Полная карточка события
     */
    @GetMapping("/{id}")
    fun getById(@PathVariable id: Long): ResponseEntity<EventDto> {
        val event = eventsService.getById(id) ?: return ResponseEntity.notFound().build()
        return ResponseEntity.ok(event)
    }

    /**
     * POST /api/v1/events/{id}/attend
     * Отметить участие
     */
    @PostMapping("/{id}/attend")
    fun attend(
        @PathVariable id: Long,
        @RequestBody request: AttendRequest
    ): ResponseEntity<Map<String, Boolean>> {
        val userId = 1L  // TODO: из JWT
        eventsService.recordAttendance(userId, id, request)
        return ResponseEntity.ok(mapOf("saved" to true))
    }

    /**
     * GET /api/v1/portfolio.pdf
     * Портфолио студента в PDF
     */
    @GetMapping("/portfolio.pdf")
    fun getPortfolio(): ResponseEntity<ByteArray> {
        val userId = 1L  // TODO: из JWT
        val pdf = eventsService.generatePortfolioPdf(userId)
        return ResponseEntity.ok()
            .header(HttpHeaders.CONTENT_DISPOSITION, "attachment; filename=\"portfolio.pdf\"")
            .contentType(MediaType.APPLICATION_PDF)
            .body(pdf)
    }
}
