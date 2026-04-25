package ru.studentspb.api.schedule

import org.springframework.cache.annotation.Cacheable
import org.springframework.stereotype.Service
import ru.studentspb.api.schedule.dto.*
import java.time.DayOfWeek
import java.time.LocalDate
import java.time.format.DateTimeFormatter

@Service
class ScheduleService {

    @Cacheable("schedule", key = "'today:' + #groupNumber")
    fun getToday(groupNumber: String): TodayScheduleResponse {
        val today = LocalDate.now()
        val weekday = today.dayOfWeek.value  // 1=пн, 7=вс

        // TODO: получить lessons из репозитория по groupNumber и weekday
        // val lessons = lessonRepository.findByGroupNumberAndWeekday(groupNumber, weekday)
        // TODO: рассчитать departure через routingService

        // Заглушка для разработки (VC1 должен замокать то же самое)
        return TodayScheduleResponse(
            date = today.format(DateTimeFormatter.ISO_LOCAL_DATE),
            lessons = emptyList(),
            departure = null
        )
    }

    fun getWeek(groupNumber: String, weekNum: Int): WeekScheduleResponse {
        // TODO: получить lessons из репозитория
        return WeekScheduleResponse(
            weekNum = weekNum,
            days = mapOf(
                "monday" to emptyList(),
                "tuesday" to emptyList(),
                "wednesday" to emptyList(),
                "thursday" to emptyList(),
                "friday" to emptyList(),
                "saturday" to emptyList()
            )
        )
    }

    fun subscribe(request: SubscribeRequest) {
        // TODO: сохранить настройки уведомлений в users
    }
}
