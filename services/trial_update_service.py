from sqlalchemy.orm import Session
from db.models import TrialUpdate


def create_trial_update(
    db: Session,
    trial_id: int,
    percent: int,
    comment: str
):
    update = TrialUpdate(
        trial_id=trial_id,
        percent=percent,
        comment=comment
    )
    db.add(update)
    db.commit()
    db.refresh(update)
    return update
