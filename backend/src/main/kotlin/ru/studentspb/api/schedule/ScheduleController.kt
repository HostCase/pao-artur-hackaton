package ru.studentspb.api.schedule

import org.springframework.http.ResponseEntity
import org.springframework.web.bind.annotation.*
import ru.studentspb.api.schedule.dto.*
import java.time.LocalDate

@RestController
@RequestMapping("/api/v1/schedule")
class ScheduleController(
    private val scheduleService: ScheduleService
) {

    /**
     * GET /api/v1/schedule/today
     * Расписание на сегодня + время выхода из дома
     */
    @GetMapping("/today")
    fun getToday(
        @RequestParam(required = false) groupNumber: String?
    ): ResponseEntity<TodayScheduleResponse> {
        // TODO: взять groupNumber из JWT если не передан
        val group = groupNumber ?: "0304"  // заглушка для разработки
        val response = scheduleService.getToday(group)
        return ResponseEntity.ok(response)
    }

    /**
     * GET /api/v1/schedule/week?n=12
     * Расписание на неделю
     */
    @GetMapping("/week")
    fun getWeek(
        @RequestParam n: Int,
        @RequestParam(required = false) groupNumber: String?
    ): ResponseEntity<WeekScheduleResponse> {
        val group = groupNumber ?: "0304"
        val response = scheduleService.getWeek(group, n)
        return ResponseEntity.ok(response)
    }

    /**
     * POST /api/v1/schedule/subscribe
     * Подписка на пуш-уведомления
     */
    @PostMapping("/subscribe")
    fun subscribe(
        @RequestBody request: SubscribeRequest
    ): ResponseEntity<Map<String, Boolean>> {
        scheduleService.subscribe(request)
        return ResponseEntity.ok(mapOf("subscribed" to true))
    }
}
