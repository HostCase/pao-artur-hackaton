package ru.studentspb

import org.springframework.boot.autoconfigure.SpringBootApplication
import org.springframework.boot.runApplication
import org.springframework.scheduling.annotation.EnableScheduling

@SpringBootApplication
@EnableScheduling
class StudentSpbApplication

fun main(args: Array<String>) {
    runApplication<StudentSpbApplication>(*args)
}
