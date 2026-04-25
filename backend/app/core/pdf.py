from __future__ import annotations

import io
from datetime import datetime
from typing import List

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from app.models import EventParticipation, User

_FONT_REGISTERED = False


def _register_font() -> str:
    global _FONT_REGISTERED
    if _FONT_REGISTERED:
        return "DejaVu"
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/Library/Fonts/Arial Unicode.ttf",
        "/System/Library/Fonts/Supplemental/Arial Unicode.ttf",
    ]
    for path in candidates:
        try:
            pdfmetrics.registerFont(TTFont("DejaVu", path))
            _FONT_REGISTERED = True
            return "DejaVu"
        except Exception:
            continue
    return "Helvetica"


ROLE_LABELS = {
    "participant": "Участник",
    "speaker": "Докладчик",
    "winner": "Победитель",
}

STATUS_LABELS = {
    "going": "Иду",
    "attended": "Участвовал",
    "skipped": "Пропустил",
    "planning": "В планах",
}


def render_portfolio_pdf(user: User, items: List[EventParticipation]) -> bytes:
    font = _register_font()
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=2 * cm,
        rightMargin=2 * cm,
        topMargin=2 * cm,
        bottomMargin=2 * cm,
        title="Портфолио студента",
    )

    styles = getSampleStyleSheet()
    h_style = ParagraphStyle(
        "H1",
        parent=styles["Title"],
        fontName=font,
        fontSize=18,
        spaceAfter=12,
    )
    body_style = ParagraphStyle(
        "Body",
        parent=styles["BodyText"],
        fontName=font,
        fontSize=10,
        leading=13,
    )
    meta_style = ParagraphStyle(
        "Meta", parent=body_style, textColor=colors.grey, fontSize=9
    )

    story = []
    story.append(Paragraph("Портфолио", h_style))
    story.append(
        Paragraph(
            f"{user.full_name or user.email} · {user.speciality or '—'}",
            meta_style,
        )
    )
    story.append(
        Paragraph(
            f"Сформировано: {datetime.now().strftime('%d.%m.%Y %H:%M')}",
            meta_style,
        )
    )
    story.append(Spacer(1, 0.5 * cm))

    if not items:
        story.append(Paragraph("Пока нет подтверждённых мероприятий.", body_style))
    else:
        rows = [["Дата", "Мероприятие", "Роль", "Статус"]]
        for p in items:
            event = p.event
            date_str = (
                event.starts_at.strftime("%d.%m.%Y") if event and event.starts_at else "—"
            )
            rows.append(
                [
                    date_str,
                    event.title if event else "—",
                    ROLE_LABELS.get(p.role or "", p.role or "—"),
                    STATUS_LABELS.get(p.status, p.status),
                ]
            )

        table = Table(rows, colWidths=[2.5 * cm, 9 * cm, 2.5 * cm, 2.5 * cm], repeatRows=1)
        table.setStyle(
            TableStyle(
                [
                    ("FONTNAME", (0, 0), (-1, -1), font),
                    ("FONTSIZE", (0, 0), (-1, -1), 9),
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1f2937")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.whitesmoke, colors.white]),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("GRID", (0, 0), (-1, -1), 0.25, colors.lightgrey),
                    ("LEFTPADDING", (0, 0), (-1, -1), 6),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                    ("TOPPADDING", (0, 0), (-1, -1), 4),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ]
            )
        )
        story.append(table)

    doc.build(story)
    return buffer.getvalue()
