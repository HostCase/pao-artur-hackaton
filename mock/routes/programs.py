from fastapi import APIRouter, Response

router = APIRouter()

MOCK_PROGRAM = {
    "id": 1,
    "code": "09.03.04",
    "name": "Программная инженерия",
    "direction": "Информатика и вычислительная техника",
    "durationYears": 4,
    "disciplines": [
        {"id": 101, "code": "Б1.О.1", "name": "Математический анализ 1", "semester": 1, "hoursTotal": 144, "hoursLect": 36, "hoursPract": 36, "hoursSelf": 72, "controlForm": "экзамен", "isElective": False, "competencies": ["ОПК-1"]},
        {"id": 102, "code": "Б1.О.2", "name": "Математический анализ 2", "semester": 2, "hoursTotal": 144, "hoursLect": 36, "hoursPract": 36, "hoursSelf": 72, "controlForm": "экзамен", "isElective": False, "competencies": ["ОПК-1"]},
        {"id": 103, "code": "Б1.О.3", "name": "Программирование 1",      "semester": 1, "hoursTotal": 108, "hoursLect": 18, "hoursPract": 54, "hoursSelf": 36, "controlForm": "зачёт",   "isElective": False, "competencies": ["ОПК-2"]},
        {"id": 104, "code": "Б1.О.4", "name": "Программирование 2",      "semester": 2, "hoursTotal": 144, "hoursLect": 18, "hoursPract": 72, "hoursSelf": 54, "controlForm": "экзамен", "isElective": False, "competencies": ["ОПК-2", "ПК-1"]},
        {"id": 105, "code": "Б1.О.5", "name": "Базы данных",             "semester": 3, "hoursTotal": 108, "hoursLect": 18, "hoursPract": 36, "hoursSelf": 54, "controlForm": "экзамен", "isElective": False, "competencies": ["ПК-1"]},
        {"id": 106, "code": "Б1.В.1", "name": "Машинное обучение",       "semester": 5, "hoursTotal": 108, "hoursLect": 36, "hoursPract": 36, "hoursSelf": 36, "controlForm": "экзамен", "isElective": False, "competencies": ["ПК-5"]},
        {"id": 107, "code": "Б1.В.Э.1", "name": "Разработка мобильных приложений", "semester": 5, "hoursTotal": 72, "hoursLect": 18, "hoursPract": 36, "hoursSelf": 18, "controlForm": "зачёт", "isElective": True, "competencies": ["ПК-3"]},
        {"id": 108, "code": "Б1.В.Э.2", "name": "Облачные технологии",  "semester": 5, "hoursTotal": 72, "hoursLect": 18, "hoursPract": 36, "hoursSelf": 18, "controlForm": "зачёт",   "isElective": True, "competencies": ["ПК-4"]},
    ]
}

MOCK_GRAPH = {
    "nodes": [
        {"id": 101, "label": "Мат.анализ 1", "semester": 1, "isElective": False},
        {"id": 102, "label": "Мат.анализ 2", "semester": 2, "isElective": False},
        {"id": 103, "label": "Программирование 1", "semester": 1, "isElective": False},
        {"id": 104, "label": "Программирование 2", "semester": 2, "isElective": False},
        {"id": 105, "label": "Базы данных", "semester": 3, "isElective": False},
        {"id": 106, "label": "Машинное обучение", "semester": 5, "isElective": False},
    ],
    "edges": [
        {"from": 101, "to": 102, "type": "prerequisite", "reason": "общий корень в названии"},
        {"from": 103, "to": 104, "type": "prerequisite", "reason": "общий корень в названии"},
        {"from": 104, "to": 105, "type": "prerequisite", "reason": "пересечение компетенций ПК-1"},
        {"from": 102, "to": 106, "type": "prerequisite", "reason": "пересечение компетенций ОПК-1"},
    ]
}


@router.get("/{program_id}")
def get_program(program_id: int):
    return MOCK_PROGRAM


@router.get("/{program_id}/graph")
def get_graph(program_id: int):
    return MOCK_GRAPH


@router.get("/{program_id}/electives")
def get_electives(program_id: int, semester: int = 5):
    electives = [d for d in MOCK_PROGRAM["disciplines"] if d["isElective"] and d["semester"] == semester]
    return electives
