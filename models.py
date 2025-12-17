from sqlalchemy import Column, Integer, String, DateTime
from datetime import datetime
from database import Base


class UserAlertingConfig(Base):
    __tablename__ = "user_alerting_config"
    id = Column(String, primary_key=True, index=True)
    mailing_active_since_flame = Column(DateTime, nullable=False, default=datetime.now())
    mailing_active_since_gas = Column(DateTime, nullable=False, default=datetime.now())


class DeviceTriggerAlertConfig(Base):
    __tablename__ = "device_trigger_alert_config"
    id = Column(Integer, primary_key=True, index=True)
    trigger_detect_time_flame = Column(Integer)
    trigger_detect_time_gas = Column(Integer)

