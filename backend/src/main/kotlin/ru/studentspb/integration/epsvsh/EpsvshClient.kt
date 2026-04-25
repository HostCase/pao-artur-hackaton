package ru.studentspb.integration.epsvsh

import org.springframework.beans.factory.annotation.Value
import org.springframework.stereotype.Component
import org.springframework.web.reactive.function.client.WebClient
import org.springframework.web.reactive.function.client.bodyToMono

/**
 * Клиент к API мероприятий ЕПНиВШ.
 * Документация: https://researchinspb.ru/api/v1/public/event/
 * Поддерживает фильтрацию: membersStatuses=student&isPublished=true
 * Пагинация: 20 записей на страницу, ~10 страниц (191 событие)
 */
@Component
class EpsvshClient(
    @Value("\${app.epsvsh.api-base}") private val baseUrl: String
) {
    private val client = WebClient.builder()
        .baseUrl(baseUrl)
        .defaultHeader("Accept", "application/json")
        .build()

    /**
     * Получить все мероприятия для студентов (с пагинацией).
     */
    fun getAllStudentEvents(): List<EpsvshEventDto> {
        val result = mutableListOf<EpsvshEventDto>()
        var page = 1
        var hasMore = true

        while (hasMore) {
            val response = try {
                client.get()
                    .uri { uri ->
                        uri.path("/public/event/")
                            .queryParam("membersStatuses", "student")
                            .queryParam("isPublished", "true")
                            .queryParam("page", page)
                            .build()
                    }
                    .retrieve()
                    .bodyToMono<EpsvshPageDto>()
                    .block()
            } catch (e: Exception) {
                null
            }

            if (response == null || response.results.isEmpty()) {
                hasMore = false
            } else {
                result.addAll(response.results)
                hasMore = response.next != null
                page++
            }
        }

        return result
    }
}

// ─── DTO для ответа ЕПНиВШ API ───────────────────────────────────────────────

data class EpsvshPageDto(
    val count: Int,
    val next: String?,
    val previous: String?,
    val results: List<EpsvshEventDto>
)

data class EpsvshEventDto(
    val id: Int,
    val title: String?,
    val titleEng: String?,
    val cypher: String?,
    val organizer: String?,
    val type: String?,
    val eventFormat: String?,
    val registrationPeriod: EpsvshPeriodDto?,
    val periods: List<EpsvshPeriodDto>?,
    val location: String?,
    val locationEng: String?,
    val coordinates: EpsvshCoordsDto?,
    val membersStatuses: List<String>?,
    val placesNumber: Int?,
    val isPublished: Boolean?,
    val status: String?
)

data class EpsvshPeriodDto(
    val start: String?,
    val end: String?
)

data class EpsvshCoordsDto(
    val lat: Double?,
    val lon: Double?
)
