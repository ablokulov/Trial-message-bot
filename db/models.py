from sqlalchemy import (
    Column,
    BigInteger,
    String,
    DateTime,
    ForeignKey,
    Integer,
    Text,
    
    
    )
from sqlalchemy.orm import relationship
from datetime import datetime
from db.base import Base

class Candidate(Base):
    __tablename__= "candidates"
    
    id          = Column(BigInteger,primary_key=True)
    telegram_id = Column(BigInteger,unique=True,nullable=False)
    username    = Column(String(255))
    full_name   = Column(String(255))
    
    trials      = relationship("Trial",back_populates="candidates")
    
    
    
class Trial(Base):
    __tablename__ = "trials"
    
    id           = Column(BigInteger,primary_key=True)
    candidate_id = Column(BigInteger, ForeignKey("candidates.id"),nullable=False)
    title        = Column(String(255),nullable=False)
    description  = Column(String,nullable=True)
    start_at     = Column(DateTime,nullable=False)
    end_at       = Column(DateTime,nullable=False)
    
    status       = Column(String(55),default="ACTIVE")
    
    candidates   = relationship("Candidate",back_populates="trials")  
     
    
    
class TrialUpdate(Base):
    __tablename__ = "trial_updates"

    id = Column(Integer, primary_key=True)
    trial_id = Column(Integer, ForeignKey("trials.id"), nullable=False)

    percent = Column(Integer, nullable=False)
    comment = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    trial = relationship("Trial")


class TrialFile(Base):
    __tablename__ = "trial_files"

    id = Column(Integer, primary_key=True)
    update_id = Column(Integer, ForeignKey("trial_updates.id"), nullable=False)

    file_path = Column(String(500), nullable=False)
    file_type = Column(String(50), nullable=False)  

    update = relationship("TrialUpdate")