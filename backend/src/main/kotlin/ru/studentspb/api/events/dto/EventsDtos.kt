package ru.studentspb.api.events.dto

import java.time.OffsetDateTime

// ─── Response: GET /api/v1/events/recommended ───────────────────────────────

data class RecommendedEventsResponse(
    val items: List<EventDto>,
    val total: Int
)

data class EventDto(
    val id: Long,
    val title: String,
    val type: String?,
    val format: String?,              // offline | online | mixed
    val startsAt: OffsetDateTime?,
    val endsAt: OffsetDateTime?,
    val registration: RegistrationDto?,
    val organizer: String?,
    val location: EventLocationDto?,
    val score: Double,                // релевантность (0–10)
    val matchReasons: List<String>,   // ["Программная инженерия", "ML"]
    val userStatus: String            // none | going | attended | skipped
)

data class RegistrationDto(
    val startsAt: OffsetDateTime?,
    val endsAt: OffsetDateTime?,
    val isOpen: Boolean,
    val daysLeft: Int?
)

data class EventLocationDto(
    val address: String?,
    val coords: EventCoordsDto?
)

data class EventCoordsDto(val lat: Double, val lon: Double)

// ─── Request: POST /api/v1/events/{id}/attend ───────────────────────────────

data class AttendRequest(
    val status: String,    // going | attended | skipped
    val role: String?,     // participant | speaker | winner | null
    val comment: String?
)
