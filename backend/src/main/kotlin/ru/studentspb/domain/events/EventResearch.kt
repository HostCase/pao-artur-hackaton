package ru.studentspb.domain.events

import jakarta.persistence.*
import org.hibernate.annotations.JdbcTypeCode
import org.hibernate.type.SqlTypes
import java.time.OffsetDateTime

@Entity
@Table(name = "events_research")
data class EventResearch(
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY)
    val id: Long = 0,

    @Column(name = "external_id", unique = true)
    val externalId: Int,

    val title: String,

    @Column(name = "title_eng")
    val titleEng: String? = null,

    val cypher: String? = null,
    val organizer: String? = null,

    @Column(name = "event_type")
    val eventType: String? = null,

    val format: String? = null,  // offline | online | mixed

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

    @JdbcTypeCode(SqlTypes.JSON)
    @Column(name = "members_statuses")
    val membersStatuses: List<String> = emptyList(),

    @Column(name = "places_number")
    val placesNumber: Int? = null,

    @JdbcTypeCode(SqlTypes.JSON)
    val raw: Map<String, Any>? = null,

    @Column(name = "synced_at")
    val syncedAt: OffsetDateTime = OffsetDateTime.now()
)
