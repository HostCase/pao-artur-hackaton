package ru.studentspb.api.schedule

import org.springframework.http.ResponseEntity
import org.springframework.web.bind.annotation.*
import ru.studentspb.api.schedule.dto.*

@RestController
@RequestMapping("/api/v1/schedule")
class ScheduleController(
    private val scheduleService: ScheduleService
) {

    @GetMapping("/today")
    fun getToday(
        @RequestParam(required = false) groupNumber: String?
    ): ResponseEntity<TodayScheduleResponse> {
        // TODO: если groupNumber не передан — взять из JWT
        val group = groupNumber ?: "0304"
        return ResponseEntity.ok(scheduleService.getToday(group))
    }

    @GetMapping("/week")
    fun getWeek(
        @RequestParam n: Int,
        @RequestParam(required = false) groupNumber: String?
    ): ResponseEntity<WeekScheduleResponse> {
        val group = groupNumber ?: "0304"
        return ResponseEntity.ok(scheduleService.getWeek(group, n))
    }

    @PostMapping("/subscribe")
    fun subscribe(@RequestBody request: SubscribeRequest): ResponseEntity<Map<String, Boolean>> {
        scheduleService.subscribe(request)
        return ResponseEntity.ok(mapOf("subscribed" to true))
    }
}
