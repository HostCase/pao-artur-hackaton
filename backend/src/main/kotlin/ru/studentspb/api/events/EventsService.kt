package ru.studentspb.api.events

import com.lowagie.text.Document
import com.lowagie.text.Font
import com.lowagie.text.FontFactory
import com.lowagie.text.Paragraph
import com.lowagie.text.pdf.PdfWriter
import org.springframework.stereotype.Service
import ru.studentspb.api.events.dto.*
import java.io.ByteArrayOutputStream
import java.time.OffsetDateTime
import java.time.ZoneOffset

@Service
class EventsService {

    // Храним статусы участия в памяти (TODO: заменить на БД)
    private val userStatuses = mutableMapOf<Long, String>()

    // ─── Mock-данные, зеркалящие Python mock-сервер ──────────────────────────

    private val now: OffsetDateTime get() = OffsetDateTime.now(ZoneOffset.UTC)

    private val mockEvents: List<EventDto> get() = listOf(
        EventDto(
            id = 301,
            title = "Конференция «Молодёжь и наука» 2026",
            type = "конференция",
            format = "offline",
            startsAt = now.plusDays(17),
            endsAt = now.plusDays(18),
            registration = RegistrationDto(
                startsAt = now.minusDays(10),
                endsAt = now.plusDays(3),
                isOpen = true,
                daysLeft = 3
            ),
            organizer = "СПбГЭТУ ЛЭТИ",
            location = EventLocationDto("ул. Профессора Попова, 5", EventCoordsDto(59.9726, 30.3172)),
            score = 9.2,
            matchReasons = listOf("Программная инженерия", "Разработка ПО"),
            userStatus = userStatuses.getOrDefault(301, "none")
        ),
        EventDto(
            id = 302,
            title = "Хакатон по машинному обучению",
            type = "конкурс",
            format = "mixed",
            startsAt = now.plusDays(30),
            endsAt = now.plusDays(31),
            registration = RegistrationDto(
                startsAt = now.minusDays(5),
                endsAt = now.plusDays(15),
                isOpen = true,
                daysLeft = 15
            ),
            organizer = "Университет ИТМО",
            location = EventLocationDto("Кронверкский пр., 49", EventCoordsDto(59.9567, 30.3087)),
            score = 8.7,
            matchReasons = listOf("ML", "Алгоритмы"),
            userStatus = userStatuses.getOrDefault(302, "none")
        ),
        EventDto(
            id = 303,
            title = "Открытая лекция «Квантовые вычисления»",
            type = "лекция",
            format = "online",
            startsAt = now.plusDays(5),
            endsAt = now.plusDays(5).plusHours(2),
            registration = RegistrationDto(
                startsAt = now.minusDays(2),
                endsAt = now.plusDays(4),
                isOpen = true,
                daysLeft = 4
            ),
            organizer = "ЕПНиВШ",
            location = null,
            score = 7.1,
            matchReasons = listOf("Физика", "Математика"),
            userStatus = userStatuses.getOrDefault(303, "none")
        ),
        EventDto(
            id = 304,
            title = "Карьерный салон ЛЭТИ",
            type = "карьерный салон",
            format = "offline",
            startsAt = now.plusDays(10),
            endsAt = now.plusDays(10).plusHours(4),
            registration = RegistrationDto(
                startsAt = now.minusDays(1),
                endsAt = now.plusDays(1),
                isOpen = true,
                daysLeft = 1
            ),
            organizer = "Центр карьеры ЛЭТИ",
            location = EventLocationDto("ул. Профессора Попова, 5", EventCoordsDto(59.9726, 30.3172)),
            score = 8.0,
            matchReasons = listOf("Студент"),
            userStatus = userStatuses.getOrDefault(304, "none")
        ),
    )

    // ─── API ─────────────────────────────────────────────────────────────────

    fun getRecommended(userId: Long, limit: Int): RecommendedEventsResponse {
        // TODO: скорер релевантности по профилю студента
        val items = mockEvents.take(limit)
        return RecommendedEventsResponse(items = items, total = items.size)
    }

    fun getById(id: Long): EventDto? = mockEvents.find { it.id == id }

    fun recordAttendance(userId: Long, eventId: Long, request: AttendRequest) {
        userStatuses[eventId] = request.status
    }

    fun generatePortfolioPdf(userId: Long): ByteArray {
        val attended = mockEvents.filter {
            userStatuses.getOrDefault(it.id, "none") == "attended"
        }

        val baos = ByteArrayOutputStream()
        val document = Document()
        PdfWriter.getInstance(document, baos)
        document.open()

        val titleFont = FontFactory.getFont(FontFactory.HELVETICA_BOLD, 16f)
        val normalFont = FontFactory.getFont(FontFactory.HELVETICA, 12f)
        val headerFont = FontFactory.getFont(FontFactory.HELVETICA_BOLD, 12f)

        document.add(Paragraph("Портфолио студента — СПбГЭТУ ЛЭТИ", titleFont))
        document.add(Paragraph(" "))
        document.add(Paragraph("Мероприятия", headerFont))
        document.add(Paragraph(" "))

        if (attended.isEmpty()) {
            document.add(Paragraph("Нет зарегистрированных мероприятий.", normalFont))
        } else {
            attended.forEachIndexed { i, e ->
                document.add(Paragraph("${i + 1}. ${e.title}", normalFont))
                document.add(Paragraph("   Организатор: ${e.organizer ?: "—"}", normalFont))
                document.add(Paragraph("   Тип: ${e.type ?: "—"}", normalFont))
                document.add(Paragraph(" "))
            }
        }

        document.close()
        return baos.toByteArray()
    }
}
