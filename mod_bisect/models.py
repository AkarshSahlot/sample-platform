from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime, Text, func
from sqlalchemy.orm import relationship
from database import Base, DeclEnum

class BisectStatus(DeclEnum):
    queued = "queued", "Queued"
    running = "running", "Running"
    finished = "finished", "Finished"
    failed = "failed", "Failed"

class BisectJob(Base):
    __tablename__ = 'bisect_job'
    __table_args__ = {'mysql_engine': 'InnoDB'}
    
    id = Column(Integer, primary_key=True)
    regression_test_id = Column(Integer, ForeignKey('regression_test.id', ondelete='CASCADE'))
    regression_test = relationship('RegressionTest')
    
    good_commit = Column(String(64), nullable=False)
    bad_commit = Column(String(64), nullable=False)
    current_commit = Column(String(64))
    
    status = Column(BisectStatus.db_type(), default=BisectStatus.queued)
    result = Column(Text()) # Store JSON-serialized results or simple string
    
    last_processed = Column(DateTime, default=func.now(), onupdate=func.now())

    def __init__(self, regression_test_id, good_commit, bad_commit):
        self.regression_test_id = regression_test_id
        self.good_commit = good_commit
        self.bad_commit = bad_commit
