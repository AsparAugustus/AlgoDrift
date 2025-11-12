import sqlite3
import json
from datetime import datetime
from typing import Dict, List, Optional, Any
import logging
from sqlalchemy import create_engine, text, Column, Integer, String, Float, DateTime, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import uuid

logger = logging.getLogger(__name__)

Base = declarative_base()

class StrategyModel(Base):
    __tablename__ = 'strategies'
    
    id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    description = Column(String)
    code = Column(String, nullable=False)
    parameters = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    status = Column(String, default='active')

class BacktestResultModel(Base):
    __tablename__ = 'backtest_results'
    
    id = Column(String, primary_key=True)
    strategy_id = Column(String, nullable=False)
    symbol = Column(String, nullable=False)
    start_date = Column(DateTime)
    end_date = Column(DateTime)
    initial_capital = Column(Float)
    final_balance = Column(Float)
    total_return_pct = Column(Float)
    metrics = Column(JSON)
    trades = Column(JSON)
    equity_curve = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)

class LiveTradeModel(Base):
    __tablename__ = 'live_trades'
    
    id = Column(String, primary_key=True)
    strategy_id = Column(String, nullable=False)
    symbol = Column(String, nullable=False)
    side = Column(String)
    entry_time = Column(DateTime)
    entry_price = Column(Float)
    exit_time = Column(DateTime)
    exit_price = Column(Float)
    quantity = Column(Float)
    pnl = Column(Float)
    status = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)

class OHLCVCacheModel(Base):
    __tablename__ = 'ohlcv_cache'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    symbol = Column(String, nullable=False)
    timeframe = Column(String, nullable=False)
    timestamp = Column(Integer, nullable=False)
    open = Column(Float)
    high = Column(Float)
    low = Column(Float)
    close = Column(Float)
    volume = Column(Float)
    cached_at = Column(DateTime, default=datetime.utcnow)

class Database:
    """Database management for trading bot"""
    
    def __init__(self, database_url: str):
        self.database_url = database_url
        self.engine = create_engine(database_url)
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
    
    def init(self):
        """Initialize database with schema"""
        Base.metadata.create_all(bind=self.engine)
        logger.info("Database initialized successfully")
    
    def get_session(self):
        """Get a database session"""
        return self.SessionLocal()
    
    def insert_strategy(
        self,
        name: str,
        code: str,
        parameters: Dict = None,
        description: str = None,
        strategy_id: str = None
    ) -> str:
        """Insert strategy into database"""
        if strategy_id is None:
            strategy_id = str(uuid.uuid4())
        
        session = self.get_session()
        try:
            strategy = StrategyModel(
                id=strategy_id,
                name=name,
                description=description,
                code=code,
                parameters=parameters,
                status='active'
            )
            session.add(strategy)
            session.commit()
            
            logger.info(f"Strategy inserted: {strategy_id}")
            return strategy_id
        except Exception as e:
            session.rollback()
            logger.error(f"Error inserting strategy: {e}")
            raise
        finally:
            session.close()
    
    def get_strategy(self, strategy_id: str) -> Optional[Dict]:
        """Get strategy by ID"""
        session = self.get_session()
        try:
            strategy = session.query(StrategyModel).filter(StrategyModel.id == strategy_id).first()
            if strategy:
                return {
                    'id': strategy.id,
                    'name': strategy.name,
                    'description': strategy.description,
                    'code': strategy.code,
                    'parameters': strategy.parameters,
                    'created_at': strategy.created_at,
                    'status': strategy.status
                }
            return None
        finally:
            session.close()
    
    def list_strategies(self) -> List[Dict]:
        """List all strategies"""
        session = self.get_session()
        try:
            strategies = session.query(StrategyModel).order_by(StrategyModel.created_at.desc()).all()
            return [
                {
                    'id': s.id,
                    'name': s.name,
                    'description': s.description,
                    'created_at': s.created_at,
                    'status': s.status
                }
                for s in strategies
            ]
        finally:
            session.close()
    
    def insert_backtest_result(
        self,
        strategy_id: str,
        symbol: str,
        start_date: str,
        end_date: str,
        initial_capital: float,
        final_balance: float,
        metrics: Dict,
        trades: List,
        equity_curve: List,
        result_id: str = None
    ) -> str:
        """Insert backtest result into database"""
        if result_id is None:
            result_id = str(uuid.uuid4())
        
        session = self.get_session()
        try:
            backtest_result = BacktestResultModel(
                id=result_id,
                strategy_id=strategy_id,
                symbol=symbol,
                start_date=datetime.fromisoformat(start_date) if isinstance(start_date, str) else start_date,
                end_date=datetime.fromisoformat(end_date) if isinstance(end_date, str) else end_date,
                initial_capital=initial_capital,
                final_balance=final_balance,
                total_return_pct=((final_balance - initial_capital) / initial_capital) * 100,
                metrics=metrics,
                trades=trades,
                equity_curve=equity_curve
            )
            session.add(backtest_result)
            session.commit()
            
            logger.info(f"Backtest result inserted: {result_id}")
            return result_id
        except Exception as e:
            session.rollback()
            logger.error(f"Error inserting backtest result: {e}")
            raise
        finally:
            session.close()
    
    def update_strategy(self, strategy_id: str, **kwargs) -> bool:
        """Update strategy in database"""
        session = self.get_session()
        try:
            strategy = session.query(StrategyModel).filter(StrategyModel.id == strategy_id).first()
            if not strategy:
                return False
            
            for key, value in kwargs.items():
                if hasattr(strategy, key):
                    setattr(strategy, key, value)
            
            strategy.updated_at = datetime.utcnow()
            session.commit()
            return True
        except Exception as e:
            session.rollback()
            logger.error(f"Error updating strategy: {e}")
            raise
        finally:
            session.close()
    
    def delete_strategy(self, strategy_id: str) -> bool:
        """Delete strategy from database"""
        session = self.get_session()
        try:
            strategy = session.query(StrategyModel).filter(StrategyModel.id == strategy_id).first()
            if not strategy:
                return False
            
            session.delete(strategy)
            session.commit()
            return True
        except Exception as e:
            session.rollback()
            logger.error(f"Error deleting strategy: {e}")
            raise
        finally:
            session.close()

    def get_backtest_result(self, result_id: str):
        """Get specific backtest result by ID"""
        session = self.get_session()
        try:
            result = session.query(BacktestResultModel).filter(
                BacktestResultModel.id == result_id
            ).first()
            
            if not result:
                return None
            
            # Return as dictionary
            return {
                'id': result.id,
                'strategy_id': result.strategy_id,
                'symbol': result.symbol,
                'start_date': result.start_date,
                'end_date': result.end_date,
                'initial_capital': result.initial_capital,
                'final_balance': result.final_balance,
                'total_return_pct': result.total_return_pct,
                'metrics': result.metrics,
                'trades': result.trades,
                'equity_curve': result.equity_curve,
                'created_at': result.created_at
            }
        finally:
            session.close()

def init_db(database_url: str):
    """Initialize database"""
    db = Database(database_url)
    db.init()
    return db