from sqlalchemy.orm import Session
from db.models import Candidate

def get_or_create_candidate(db:Session,telegram_id:int,username:str | None, full_name:str)-> Candidate:
    
    
    candidate = (db.query(Candidate).filter(Candidate.telegram_id == telegram_id).first())
    
    if candidate:
        return candidate
    
    candidate = Candidate(telegram_id=telegram_id,username=username,full_name=full_name)
    
    db.add(candidate)
    db.commit()
    db.refresh(candidate)
    
    
    return candidate