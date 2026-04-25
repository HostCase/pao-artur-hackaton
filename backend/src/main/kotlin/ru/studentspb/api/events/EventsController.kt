package ru.studentspb.api.events

import org.springframework.http.HttpHeaders
import org.springframework.http.MediaType
import org.springframework.http.ResponseEntity
import org.springframework.web.bind.annotation.*
import ru.studentspb.api.events.dto.*

@RestController
@RequestMapping("/api/v1")
class EventsController(
    private val eventsService: EventsService
) {

    @GetMapping("/events/recommended")
    fun getRecommended(
        @RequestParam(defaultValue = "20") limit: Int
    ): ResponseEntity<RecommendedEventsResponse> {
        val userId = 1L  // TODO: из JWT
        return ResponseEntity.ok(eventsService.getRecommended(userId, limit))
    }

    @GetMapping("/events/{id}")
    fun getById(@PathVariable id: Long): ResponseEntity<EventDto> {
        val event = eventsService.getById(id) ?: return ResponseEntity.notFound().build()
        return ResponseEntity.ok(event)
    }

    @PostMapping("/events/{id}/attend")
    fun attend(
        @PathVariable id: Long,
        @RequestBody request: AttendRequest
    ): ResponseEntity<Map<String, Boolean>> {
        val userId = 1L  // TODO: из JWT
        eventsService.recordAttendance(userId, id, request)
        return ResponseEntity.ok(mapOf("saved" to true))
    }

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
