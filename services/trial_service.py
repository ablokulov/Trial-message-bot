from sqlalchemy.orm import  Session
from datetime import datetime,timezone
from db.models import Trial, Candidate

def get_active_trial_for_candidate(db:Session,candidate:Candidate)->Trial|None :
    now = datetime.now(timezone.utc)
    return (
        db.query(Trial)
        .filter(
            Trial.candidate_id == candidate.id,
            Trial.status == "ACTIVE",
            Trial.start_at <= now,
            Trial.end_at >= now
        )
        .order_by(Trial.start_at.desc())
        .first()
    )
    