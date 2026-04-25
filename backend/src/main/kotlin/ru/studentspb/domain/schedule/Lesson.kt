package ru.studentspb.domain.schedule

import jakarta.persistence.*
import java.time.LocalTime

@Entity
@Table(name = "lessons")
data class Lesson(
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY)
    val id: Long = 0,

    @Column(name = "group_id")
    val groupId: Int,

    @Column(name = "week_num")
    val weekNum: Int,

    val weekday: Int,           // 1=пн, 7=вс

    @Column(name = "time_start")
    val timeStart: LocalTime,

    @Column(name = "time_end")
    val timeEnd: LocalTime,

    val subject: String,
    val teacher: String? = null,
    val room: String? = null,

    @Column(name = "building_id")
    val buildingId: Int? = null,

    @Column(name = "lesson_type")
    val lessonType: String? = null  // лекция | практика | лаб
)
