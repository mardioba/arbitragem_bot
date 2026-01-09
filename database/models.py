from sqlalchemy import create_engine, Column, Integer, Float, String, DateTime
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()

class TradeLog(Base):
    __tablename__ = 'trades'
    id = Column(Integer, primary_key=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    pair = Column(String)
    side_binance = Column(String) # LONG/SHORT
    side_bybit = Column(String)
    funding_binance = Column(Float)
    funding_bybit = Column(Float)
    spread = Column(Float)
    profit_estimated = Column(Float)
    status = Column(String) # SIMULATED / REAL
    strategy_type = Column(String) # INTER_EXCHANGE, BINANCE_SPOT_FUT, etc.

# Adicione esta classe ao seu database/models.py
class FundingHistory(Base):
    __tablename__ = 'funding_history'
    id = Column(Integer, primary_key=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    pair = Column(String)
    rate_binance = Column(Float)
    rate_bybit = Column(Float)
    spread = Column(Float)

# Certifique-se de que o main.py execute: Base.metadata.create_all(engine_db)