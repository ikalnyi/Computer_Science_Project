import threading

from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from database import engine, get_db
import RPi.GPIO as GPIO
import models, schemas
from flame_sensor import FlameSensor
from mq5_sensor import GasSensor

GPIO.setmode(GPIO.BCM)
GPIO.setwarnings(False)

flame = FlameSensor(7)
gas = GasSensor(23)

flame.setup()
gas.setup()

app = FastAPI()

models.Base.metadata.create_all(bind=engine)

@app.on_event("startup")
def start_sensors():
    threading.Thread(target=flame.run, daemon=True).start()
    threading.Thread(target=gas.run, daemon=True).start()


@app.on_event("shutdown")
def stop_sensors():
    flame.stop()
    gas.stop()
    GPIO.cleanup()

@app.post("/user/alert/config/", response_model=schemas.UserAlertingConfigResponse)
async def create_alert_config(alert_config: schemas.UserAlertingConfigCreate, db: Session = Depends(get_db)):
    db_alert = models.UserAlertingConfig(**alert_config.model_dump())
    db.add(db_alert)
    db.commit()
    db.refresh(db_alert)
    return db_alert


@app.get("/user/alert/config/{alert_id}", response_model=schemas.UserAlertingConfigResponse)
async def get_alert_config(alert_id: str, db: Session = Depends(get_db)):
    db_alert = db.query(models.UserAlertingConfig).filter(models.UserAlertingConfig.id == alert_id).first()
    if db_alert is None:
        raise HTTPException(status_code=404, detail=f"User alerting configuration with id ${alert_id} not found")
    return db_alert


@app.delete("/user/alert/config/{alert_id}", response_model=schemas.UserAlertingConfigResponse)
async def delete_alert_config(alert_id: str, db: Session = Depends(get_db)):
    delete_alert = db.query(models.UserAlertingConfig).filter(models.UserAlertingConfig.id == alert_id).first()
    if delete_alert is None:
        raise HTTPException(status_code=404, detail=f"User alerting configuration with id ${alert_id} not found")

    db.delete(delete_alert)
    db.commit()
    return delete_alert


@app.post("/device/alert/config/", response_model=schemas.DeviceTriggerAlertConfigResponse)
async def create_device_alert_config(device_alert_config: schemas.DeviceTriggerAlertConfigCreate, db: Session = Depends(get_db)):
    device_alert_conf = models.DeviceTriggerAlertConfig(**device_alert_config.model_dump())
    db.add(device_alert_conf)
    db.commit()
    db.refresh(device_alert_conf)
    return device_alert_conf


@app.get("/device/alert/config/{device_alert_config_id}", response_model=schemas.DeviceTriggerAlertConfigResponse)
async def get_device_alert_config(device_alert_config_id: int, db: Session = Depends(get_db)):
    device_alert_config = db.query(models.DeviceTriggerAlertConfig).filter(models.DeviceTriggerAlertConfig.id == device_alert_config_id).first()
    if device_alert_config is None:
        raise HTTPException(status_code=404, detail=f"Device alerting configuration with id ${device_alert_config_id} not found")
    return device_alert_config


@app.put("/device/alert/config/{device_alert_config_id}", response_model=schemas.DeviceTriggerAlertConfigResponse)
async def update_device_alert_config(device_alert_config_id: int, device_alert_update: schemas.DeviceTriggerAlertConfigCreate,  db: Session = Depends(get_db)):
    device_alert_conf = db.query(models.DeviceTriggerAlertConfig).filter(models.DeviceTriggerAlertConfig.id == device_alert_config_id).first()
    if device_alert_conf is None:
        raise HTTPException(status_code=404, detail=f"Device alerting configuration with id ${device_alert_config_id} not found")
    device_alert_conf.trigger_detect_time_flame = device_alert_update.trigger_detect_time_flame
    device_alert_conf.trigger_detect_time_gas = device_alert_update.trigger_detect_time_gas
    db.commit()
    db.refresh(device_alert_conf)
    return device_alert_conf


@app.delete("/device/alert/config/{device_alert_config_id}", response_model=schemas.DeviceTriggerAlertConfigResponse)
async def delete_device_alert_config(device_alert_config_id: int, db: Session = Depends(get_db)):
    device_alert_conf = db.query(models.DeviceTriggerAlertConfig).filter(models.DeviceTriggerAlertConfig.id == device_alert_config_id).first()
    if device_alert_conf is None:
        raise HTTPException(status_code=404, detail=f"Device alerting configuration with id ${device_alert_config_id} not found")

    db.delete(device_alert_conf)
    db.commit()
    return device_alert_conf


# if __name__ == "__main__":
#     # db = SessionLocal()
#     # alert_config = get_alert_config_local("sfinks20152018@gmail.com", db)
#     # print(alert_config.id, alert_config.mailing_interval)
#     import uvicorn
#
#     uvicorn.run(app, host="127.0.0.1", port=8000)
#
#     start_flame_detection()
#     start_gas_detection()

