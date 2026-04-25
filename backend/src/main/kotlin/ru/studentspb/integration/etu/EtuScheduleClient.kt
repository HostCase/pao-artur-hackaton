package ru.studentspb.integration.etu

import org.springframework.beans.factory.annotation.Value
import org.springframework.stereotype.Component
import org.springframework.web.reactive.function.client.WebClient
import org.springframework.web.reactive.function.client.bodyToMono

/**
 * Клиент к API расписания ЛЭТИ.
 * Документация: https://digital.etu.ru/api/docs-public/
 */
@Component
class EtuScheduleClient(
    @Value("\${app.etu.api-base}") private val baseUrl: String
) {
    private val client = WebClient.builder()
        .baseUrl(baseUrl)
        .defaultHeader("Accept", "application/json")
        .build()

    fun getGroupSchedule(groupNumber: String): List<EtuScheduleObjectDto> {
        return try {
            client.get()
                .uri("/schedule/objects/publicated?groupNumber={g}", groupNumber)
                .retrieve()
                .bodyToMono<List<EtuScheduleObjectDto>>()
                .block() ?: emptyList()
        } catch (e: Exception) {
            emptyList()
        }
    }
}

// ─── DTO внешнего API ЛЭТИ (сокращённые поля) ────────────────────────────────

data class EtuScheduleObjectDto(
    val id: Long?,
    val lesson: EtuLessonDto? = null,
    val semesterSeasons: List<Any> = emptyList()
)

data class EtuLessonDto(
    val subject: Map<String, Any>? = null,
    val teacher: Map<String, Any>? = null,
    val newTeacher: Map<String, Any>? = null,
    val auditoriumReservation: Map<String, Any>? = null,
    val newAuditoriumReservation: Map<String, Any>? = null
)
