package ru.studentspb.api.schedule.dto

import java.time.OffsetDateTime

// ─── Response: GET /api/v1/schedule/today ───────────────────────────────────

data class TodayScheduleResponse(
    val date: String,                     // "2026-04-25"
    val lessons: List<LessonDto>,
    val departure: DepartureDto?          // null если уроков нет или дом не указан
)

data class LessonDto(
    val id: Long,
    val timeStart: String,                // "09:00"
    val timeEnd: String,                  // "10:30"
    val subject: String,
    val type: String?,                    // "лекция" | "практика" | "лаб"
    val teacher: String?,
    val room: String?,
    val building: BuildingDto?,
    val transitionFromPrev: TransitionDto? // null для первой пары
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
    val mode: String,        // "walking"
    val warning: String?     // "мало времени!"
)

data class DepartureDto(
    val leaveAt: String,         // "08:12"
    val arriveBy: String,        // "08:50"
    val durationMin: Int,
    val legs: List<RouteLegDto>
)

data class RouteLegDto(
    val mode: String,            // "walking" | "bus" | "metro" | "tram"
    val route: String?,          // "191", "M2" — null для пешком
    val from: String,
    val to: String,
    val durationMin: Int
)

// ─── Response: GET /api/v1/schedule/week ────────────────────────────────────

data class WeekScheduleResponse(
    val weekNum: Int,
    val days: Map<String, List<LessonDto>>  // "monday" -> [...]
)

// ─── Request: POST /api/v1/schedule/subscribe ───────────────────────────────

data class SubscribeRequest(
    val channels: List<String>,           // ["telegram", "fcm"]
    val fcmToken: String?,
    val notifyDeparture: Boolean = true,
    val notifyChanges: Boolean = true,
    val departureBufferMin: Int = 10
)
