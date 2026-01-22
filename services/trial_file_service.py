from sqlalchemy.orm import Session
from db.models import TrialFile

def save_trial_file(
    db: Session,
    update_id: int,
    file_path: str,
    file_type: str
):
    file = TrialFile(
        update_id=update_id,
        file_path=file_path,
        file_type=file_type
    )
    db.add(file)
    db.commit()
    db.refresh(file)
    return file
