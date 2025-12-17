from datetime import datetime
from sqlalchemy.orm import Session
from database import SessionLocal
import models
import time

def get_all_users_configs(db: Session):
    user_alerts = db.query(models.UserAlertingConfig).all()
    return user_alerts

def update_times(db: Session, config_id: str, time_flame = None, time_gas = None):
    if time_flame is None and time_gas is None:
        return False
    user_config = db.query(models.UserAlertingConfig).filter(models.UserAlertingConfig.id == config_id).first()
    if user_config is None:
        return False
    if time_flame is not None:
        user_config.mailing_active_since_flame = datetime.fromtimestamp(time_flame)
    if time_gas is not None:
        user_config.mailing_active_since_gas = datetime.fromtimestamp(time_gas)

    db.commit()
    db.refresh(user_config)
    return user_config

def get_alarm_time_gas(db: Session, config_id: int):
    alarm_time_gas = db.query(models.DeviceTriggerAlertConfig).filter(models.DeviceTriggerAlertConfig.id == config_id).first()
    if alarm_time_gas is None:
        return 5

    return alarm_time_gas.trigger_detect_time_gas


def get_alarm_time_flame(db: Session, config_id: int):
    alarm_time_flame = db.query(models.DeviceTriggerAlertConfig).filter(
        models.DeviceTriggerAlertConfig.id == config_id).first()
    if alarm_time_flame is None:
        return 5

    return alarm_time_flame.trigger_detect_time_flame