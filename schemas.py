from pydantic import BaseModel
from datetime import datetime


class UserAlertingConfigCreate(BaseModel):
    id: str


class UserAlertingConfigResponse(BaseModel):
    id: str
    mailing_active_since_flame: datetime
    mailing_active_since_gas: datetime

    class ConfigDict:
        from_attributes = True


class DeviceTriggerAlertConfigCreate(BaseModel):
    trigger_detect_time_flame: int
    trigger_detect_time_gas: int


class DeviceTriggerAlertConfigResponse(BaseModel):
    id: int
    trigger_detect_time_flame: int
    trigger_detect_time_gas: int