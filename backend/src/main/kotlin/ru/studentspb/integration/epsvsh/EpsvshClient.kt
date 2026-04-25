package ru.studentspb.integration.epsvsh

import org.springframework.beans.factory.annotation.Value
import org.springframework.stereotype.Component
import org.springframework.web.reactive.function.client.WebClient
import org.springframework.web.reactive.function.client.bodyToMono

/**
 * Клиент к API мероприятий ЕПНиВШ.
 * Документация: https://researchinspb.ru/api/v1/public/event/
 */
@Component
class EpsvshClient(
    @Value("\${app.epsvsh.api-base}") private val baseUrl: String
) {
    private val client = WebClient.builder()
        .baseUrl(baseUrl)
        .defaultHeader("Accept", "application/json")
        .build()

    fun getEvents(page: Int = 1, pageSize: Int = 20): EpsvshPageDto {
        return try {
            client.get()
                .uri("/public/event/?page={p}&page_size={s}", page, pageSize)
                .retrieve()
                .bodyToMono<EpsvshPageDto>()
                .block() ?: EpsvshPageDto(0, null, null, emptyList())
        } catch (e: Exception) {
            EpsvshPageDto(0, null, null, emptyList())
        }
    }
}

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
    val eventType: String?,
    val format: String?,
    val regStart: String?,
    val regEnd: String?,
    val startsAt: String?,
    val endsAt: String?,
    val location: String?,
    val lat: Double?,
    val lon: Double?,
    val placesNumber: Int?
)
