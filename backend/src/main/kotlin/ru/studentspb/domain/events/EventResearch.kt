package ru.studentspb.domain.events

import jakarta.persistence.*
import java.time.OffsetDateTime

@Entity
@Table(name = "events_research")
data class EventResearch(
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY)
    val id: Long = 0,

    @Column(name = "external_id", unique = true)
    val externalId: Int,

    val title: String,
    val organizer: String? = null,

    @Column(name = "event_type")
    val eventType: String? = null,

    val format: String? = null,

    @Column(name = "reg_start")
    val regStart: OffsetDateTime? = null,

    @Column(name = "reg_end")
    val regEnd: OffsetDateTime? = null,

    @Column(name = "starts_at")
    val startsAt: OffsetDateTime? = null,

    @Column(name = "ends_at")
    val endsAt: OffsetDateTime? = null,

    val lat: Double? = null,
    val lon: Double? = null,
    val location: String? = null,

    @Column(name = "synced_at")
    val syncedAt: OffsetDateTime = OffsetDateTime.now()
)
