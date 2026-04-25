package ru.studentspb.api.programs.dto

// ─── Response: GET /api/v1/programs/{id} ────────────────────────────────────

data class ProgramResponse(
    val id: Int,
    val code: String,             // "09.03.04"
    val name: String,             // "Программная инженерия"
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
    val controlForm: String?,     // "экзамен" | "зачёт" | "кр"
    val isElective: Boolean,
    val competencies: List<String>
)

// ─── Response: GET /api/v1/programs/{id}/graph ──────────────────────────────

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
    val type: String,    // "prerequisite"
    val reason: String   // "общий корень в названии"
)
