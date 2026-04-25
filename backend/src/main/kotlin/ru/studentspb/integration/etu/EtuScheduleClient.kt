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

    /**
     * Получить расписание группы на неделю.
     * GET /schedule/groups/{groupId}/week/{weekNum}
     */
    fun getGroupWeekSchedule(groupId: String, weekNum: Int): EtuWeekScheduleDto? {
        return try {
            client.get()
                .uri("/schedule/groups/{groupId}/week/{weekNum}", groupId, weekNum)
                .retrieve()
                .bodyToMono<EtuWeekScheduleDto>()
                .block()
        } catch (e: Exception) {
            // Graceful degradation: API недоступен → возвращаем null, берём из кеша
            null
        }
    }
}

// ─── DTO для ответа ЛЭТИ API ─────────────────────────────────────────────────
// TODO: заполнить реальные поля после изучения Swagger digital.etu.ru/api/docs-public/

data class EtuWeekScheduleDto(
    val lessons: List<EtuLessonDto> = emptyList()
)

data class EtuLessonDto(
    val time: String?,
    val subject: String?,
    val teacher: String?,
    val room: String?,
    val building: String?,
    val type: String?
)
