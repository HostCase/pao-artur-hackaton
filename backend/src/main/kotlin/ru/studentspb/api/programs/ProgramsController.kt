package ru.studentspb.api.programs

import org.springframework.http.ResponseEntity
import org.springframework.web.bind.annotation.*
import ru.studentspb.api.programs.dto.*

@RestController
@RequestMapping("/api/v1/programs")
class ProgramsController(
    private val programsService: ProgramsService
) {

    @GetMapping("/{id}")
    fun getProgram(@PathVariable id: Int): ResponseEntity<ProgramResponse> =
        ResponseEntity.ok(programsService.getProgram(id))

    @GetMapping("/{id}/graph")
    fun getGraph(@PathVariable id: Int): ResponseEntity<ProgramGraphResponse> =
        ResponseEntity.ok(programsService.buildGraph(id))

    @GetMapping("/{id}/electives")
    fun getElectives(
        @PathVariable id: Int,
        @RequestParam(defaultValue = "5") semester: Int
    ): ResponseEntity<List<DisciplineDto>> =
        ResponseEntity.ok(programsService.getElectives(id, semester))
}
