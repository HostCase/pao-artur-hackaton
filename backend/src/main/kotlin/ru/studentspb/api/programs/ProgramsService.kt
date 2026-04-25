package ru.studentspb.api.programs

import org.springframework.cache.annotation.Cacheable
import org.springframework.stereotype.Service
import ru.studentspb.api.programs.dto.*

@Service
class ProgramsService {

    // ─── Mock-данные, зеркалящие Python mock-сервер ──────────────────────────

    private val disciplines = listOf(
        DisciplineDto(101, "Б1.О.1",   "Математический анализ 1",          1, 144, 36, 36, 72, "экзамен", false, listOf("ОПК-1")),
        DisciplineDto(102, "Б1.О.2",   "Математический анализ 2",          2, 144, 36, 36, 72, "экзамен", false, listOf("ОПК-1")),
        DisciplineDto(103, "Б1.О.3",   "Программирование 1",               1, 108, 18, 54, 36, "зачёт",   false, listOf("ОПК-2")),
        DisciplineDto(104, "Б1.О.4",   "Программирование 2",               2, 144, 18, 72, 54, "экзамен", false, listOf("ОПК-2", "ПК-1")),
        DisciplineDto(105, "Б1.О.5",   "Базы данных",                      3, 108, 18, 36, 54, "экзамен", false, listOf("ПК-1")),
        DisciplineDto(106, "Б1.В.1",   "Машинное обучение",                5, 108, 36, 36, 36, "экзамен", false, listOf("ПК-5")),
        DisciplineDto(107, "Б1.В.Э.1", "Разработка мобильных приложений",  5,  72, 18, 36, 18, "зачёт",   true,  listOf("ПК-3")),
        DisciplineDto(108, "Б1.В.Э.2", "Облачные технологии",              5,  72, 18, 36, 18, "зачёт",   true,  listOf("ПК-4")),
    )

    private val mockProgram = ProgramResponse(
        id = 1,
        code = "09.03.04",
        name = "Программная инженерия",
        direction = "Информатика и вычислительная техника",
        durationYears = 4,
        disciplines = disciplines
    )

    private val mockGraph = ProgramGraphResponse(
        nodes = listOf(
            GraphNode(101, "Мат.анализ 1",          1, false),
            GraphNode(102, "Мат.анализ 2",          2, false),
            GraphNode(103, "Программирование 1",    1, false),
            GraphNode(104, "Программирование 2",    2, false),
            GraphNode(105, "Базы данных",           3, false),
            GraphNode(106, "Машинное обучение",     5, false),
        ),
        edges = listOf(
            GraphEdge(101, 102, "prerequisite", "общий корень в названии"),
            GraphEdge(103, 104, "prerequisite", "общий корень в названии"),
            GraphEdge(104, 105, "prerequisite", "пересечение компетенций ПК-1"),
            GraphEdge(102, 106, "prerequisite", "пересечение компетенций ОПК-1"),
        )
    )

    // ─── API ─────────────────────────────────────────────────────────────────

    @Cacheable("programs", key = "#id")
    fun getProgram(id: Int): ProgramResponse = mockProgram  // TODO: из БД

    fun buildGraph(programId: Int): ProgramGraphResponse = mockGraph  // TODO: алгоритм GraphBuilder

    fun getElectives(programId: Int, semester: Int): List<DisciplineDto> =
        disciplines.filter { it.isElective && it.semester == semester }
}
