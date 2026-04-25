package ru.studentspb.api.schedule

import org.springframework.cache.annotation.Cacheable
import org.springframework.stereotype.Service
import ru.studentspb.api.schedule.dto.*
import java.time.LocalDate
import java.time.format.DateTimeFormatter

@Service
class ScheduleService {

    // ─── Mock-данные, зеркалящие Python mock-сервер ──────────────────────────

    private val buildings = mapOf(
        1 to BuildingDto(1, "1 корпус", "ул. Профессора Попова, 5, корп. 1", CoordsDto(59.9725, 30.3165)),
        2 to BuildingDto(2, "2 корпус", "ул. Профессора Попова, 5, корп. 2", CoordsDto(59.9723, 30.3168)),
        3 to BuildingDto(3, "3 корпус", "ул. Профессора Попова, 5, корп. 3", CoordsDto(59.9722, 30.3172)),
        4 to BuildingDto(4, "4 корпус", "ул. Профессора Попова, 5, корп. 4", CoordsDto(59.9721, 30.3175)),
        5 to BuildingDto(5, "5 корпус", "ул. Профессора Попова, 5, корп. 5", CoordsDto(59.9720, 30.3178)),
        7 to BuildingDto(7, "7 корпус", "ул. Льва Толстого, 2",             CoordsDto(59.9719, 30.3185)),
    )

    private val lessonsNormal = listOf(
        LessonDto(1001, "09:00", "10:30", "Математический анализ", "лекция",
            "Иванов И.И.", "5212", buildings[5], false, null),
        LessonDto(1002, "10:50", "12:20", "Физика", "практика",
            "Петров П.П.", "3104", buildings[3], false,
            TransitionDto(8, "walking", null)),
        LessonDto(1003, "14:00", "15:30", "Программирование", "лаб",
            "Сидоров С.С.", "1301", buildings[1], false, null),
    )

    private val lessonsTransit = listOf(
        LessonDto(2001, "09:00", "10:30", "Теория автоматов", "лекция",
            "Кузнецов К.К.", "5310", buildings[5], false, null),
        LessonDto(2002, "10:50", "12:20", "Базы данных", "лаб",
            "Морозов М.М.", "7205", buildings[7], false,
            TransitionDto(15, "walking", "мало времени!")),
        LessonDto(2003, "14:00", "15:30", "Операционные системы", "практика",
            "Лебедев Л.Л.", "3201", buildings[3], false,
            TransitionDto(12, "walking", null)),
    )

    private val departureNormal = DepartureDto(
        leaveAt = "08:12",
        arriveBy = "08:50",
        durationMin = 38,
        legs = listOf(
            RouteLegDto("walking", null,  "Дом",                "Ост. Чкаловская",    5),
            RouteLegDto("bus",    "191", "Ост. Чкаловская",   "Ост. Петроградская", 18),
            RouteLegDto("walking", null,  "Ост. Петроградская", "5 корпус",           10),
        )
    )

    private val departureTransit = DepartureDto(
        leaveAt = "08:20",
        arriveBy = "08:50",
        durationMin = 30,
        legs = listOf(
            RouteLegDto("walking", null, "Дом",             "Ост. Чкаловская", 5),
            RouteLegDto("bus",    "46", "Ост. Чкаловская", "ЛЭТИ",            20),
            RouteLegDto("walking", null, "ЛЭТИ",            "5 корпус",        5),
        )
    )

    // ─── API ─────────────────────────────────────────────────────────────────

    @Cacheable("schedule", key = "'today:' + #groupNumber")
    fun getToday(groupNumber: String): TodayScheduleResponse {
        // TODO: получить реальные данные из ETU API через EtuScheduleClient
        val today = LocalDate.now().format(DateTimeFormatter.ISO_LOCAL_DATE)
        return TodayScheduleResponse(
            date = today,
            lessons = lessonsNormal,
            departure = departureNormal
        )
    }

    fun getWeek(groupNumber: String, weekNum: Int): WeekScheduleResponse {
        // TODO: получить реальные данные из репозитория
        return WeekScheduleResponse(
            weekNum = weekNum,
            days = mapOf(
                "monday"    to lessonsNormal,
                "tuesday"   to emptyList(),
                "wednesday" to lessonsTransit,
                "thursday"  to lessonsNormal.take(2),
                "friday"    to emptyList(),
                "saturday"  to emptyList(),
            )
        )
    }

    fun subscribe(request: SubscribeRequest) {
        // TODO: сохранить настройки уведомлений в users
    }
}
