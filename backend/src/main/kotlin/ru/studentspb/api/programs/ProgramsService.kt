package ru.studentspb.api.programs

import org.springframework.cache.annotation.Cacheable
import org.springframework.stereotype.Service
import ru.studentspb.api.programs.dto.*

@Service
class ProgramsService {

    @Cacheable("programs", key = "#id")
    fun getProgram(id: Int): ProgramResponse? {
        // TODO: достать из БД таблицы programs + disciplines
        return null
    }

    fun buildGraph(programId: Int): ProgramGraphResponse {
        // TODO:
        // 1. Достать все disciplines для программы
        // 2. Для каждой пары дисциплин проверить:
        //    a) Общий корень в названии (мат.анализ 1 → мат.анализ 2)
        //    b) Пересечение competencies
        // 3. Построить nodes + edges
        return ProgramGraphResponse(nodes = emptyList(), edges = emptyList())
    }

    fun getElectives(programId: Int, semester: Int): List<DisciplineDto> {
        // TODO: достать disciplines с is_elective=true и semester=semester
        return emptyList()
    }
}
