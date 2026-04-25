package ru.studentspb.domain.user

import jakarta.persistence.*
import java.time.OffsetDateTime

@Entity
@Table(name = "users")
data class User(
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY)
    val id: Long = 0,

    @Column(name = "telegram_id", unique = true)
    val telegramId: Long? = null,

    @Column(unique = true)
    val email: String? = null,

    @Column(name = "group_number")
    val groupNumber: String? = null,

    @Column(name = "home_address")
    val homeAddress: String? = null,

    @Column(name = "home_lat")
    val homeLat: Double? = null,

    @Column(name = "home_lon")
    val homeLon: Double? = null,

    @Column(name = "fcm_token")
    val fcmToken: String? = null,

    @Column(name = "notify_departure")
    val notifyDeparture: Boolean = true,

    @Column(name = "notify_changes")
    val notifyChanges: Boolean = true,

    @Column(name = "departure_buffer_min")
    val departureBufferMin: Int = 10,

    @Column(name = "onboarded_at")
    val onboardedAt: OffsetDateTime = OffsetDateTime.now()
)
