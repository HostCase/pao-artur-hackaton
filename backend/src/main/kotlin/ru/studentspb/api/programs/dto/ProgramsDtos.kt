package ru.studentspb.api.programs.dto

data class ProgramResponse(
    val id: Int,
    val code: String,
    val name: String,
    val direction: String?,
    val durationYears: Int,
    val disciplines: List<DisciplineDto>
)

data class DisciplineDto(
    val id: Int,
    val code: String?,
    val name: String,
    val semester: Int,
    val hoursTotal: Int,
    val hoursLect: Int,
    val hoursPract: Int,
    val hoursSelf: Int,
    val controlForm: String?,
    val isElective: Boolean,
    val competencies: List<String>
)

data class ProgramGraphResponse(
    val nodes: List<GraphNode>,
    val edges: List<GraphEdge>
)

data class GraphNode(
    val id: Int,
    val label: String,
    val semester: Int,
    val isElective: Boolean
)

data class GraphEdge(
    val from: Int,
    val to: Int,
    val type: String,
    val reason: String
)
