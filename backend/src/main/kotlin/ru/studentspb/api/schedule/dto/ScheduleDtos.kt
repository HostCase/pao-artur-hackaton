package ru.studentspb.api.schedule.dto

// ─── Response: GET /api/v1/schedule/today ───────────────────────────────────
// JSON сериализуется в snake_case глобально через application.yml

data class TodayScheduleResponse(
    val date: String,
    val lessons: List<LessonDto>,
    val departure: DepartureDto?
)

data class LessonDto(
    val id: Long,
    val timeStart: String,
    val timeEnd: String,
    val subject: String,
    val type: String?,
    val teacher: String?,
    val room: String?,
    val building: BuildingDto?,
    val isRemote: Boolean = false,
    val transitionFromPrev: TransitionDto?
)

data class BuildingDto(
    val id: Int,
    val name: String,
    val address: String,
    val coords: CoordsDto
)

data class CoordsDto(val lat: Double, val lon: Double)

data class TransitionDto(
    val durationMin: Int,
    val mode: String,
    val warning: String?
)

data class DepartureDto(
    val leaveAt: String,
    val arriveBy: String,
    val durationMin: Int,
    val legs: List<RouteLegDto>
)

data class RouteLegDto(
    val mode: String,
    val route: String?,
    val from: String,
    val to: String,
    val durationMin: Int
)

// ─── Response: GET /api/v1/schedule/week ────────────────────────────────────

data class WeekScheduleResponse(
    val weekNum: Int,
    val days: Map<String, List<LessonDto>>
)

// ─── Request: POST /api/v1/schedule/subscribe ───────────────────────────────

data class SubscribeRequest(
    val channels: List<String>,
    val fcmToken: String?,
    val notifyDeparture: Boolean = true,
    val notifyChanges: Boolean = true,
    val departureBufferMin: Int = 10
)
