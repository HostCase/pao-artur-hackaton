package ru.studentspb.api.programs

import org.springframework.http.ResponseEntity
import org.springframework.web.bind.annotation.*
import ru.studentspb.api.programs.dto.*

@RestController
@RequestMapping("/api/v1/programs")
class ProgramsController(
    private val programsService: ProgramsService
) {

    /**
     * GET /api/v1/programs/{id}
     * Полный учебный план
     */
    @GetMapping("/{id}")
    fun getProgram(@PathVariable id: Int): ResponseEntity<ProgramResponse> {
        val program = programsService.getProgram(id) ?: return ResponseEntity.notFound().build()
        return ResponseEntity.ok(program)
    }

    /**
     * GET /api/v1/programs/{id}/graph
     * DAG-граф связей дисциплин
     */
    @GetMapping("/{id}/graph")
    fun getGraph(@PathVariable id: Int): ResponseEntity<ProgramGraphResponse> {
        return ResponseEntity.ok(programsService.buildGraph(id))
    }

    /**
     * GET /api/v1/programs/{id}/electives?semester=5
     * Сравнение элективов семестра
     */
    @GetMapping("/{id}/electives")
    fun getElectives(
        @PathVariable id: Int,
        @RequestParam semester: Int
    ): ResponseEntity<List<DisciplineDto>> {
        return ResponseEntity.ok(programsService.getElectives(id, semester))
    }
}
