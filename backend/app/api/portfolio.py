from fastapi import APIRouter, Depends
from fastapi.responses import Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.core.pdf import render_portfolio_pdf
from app.models import EventParticipation, User

router = APIRouter(prefix="/api/portfolio", tags=["portfolio"])


@router.get("/pdf")
async def portfolio_pdf(
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
):
    items = db.scalars(
        select(EventParticipation)
        .where(EventParticipation.user_id == current.id)
        .where(EventParticipation.status.in_(["going", "attended"]))
    ).all()
    pdf_bytes = render_portfolio_pdf(current, items)
    headers = {"Content-Disposition": 'attachment; filename="portfolio.pdf"'}
    return Response(content=pdf_bytes, media_type="application/pdf", headers=headers)
