import RPi.GPIO as GPIO
import time
import os
from dotenv import load_dotenv
from alert_mailer import send_email
from database import SessionLocal
from crud import get_all_users_configs, update_times, get_alarm_time_gas

load_dotenv()

class GasSensor:
    def __init__(self, pin):
        self.pin = pin
        self.running = False
        self.gas_start_time = None
        self.db = SessionLocal()
        self.alarm_time = get_alarm_time_gas(self.db, 1)

    def setup(self):
        GPIO.setup(self.pin, GPIO.IN, pull_up_down=GPIO.PUD_DOWN)

        print("[INFO]: Warming up the gas sensor...")
        time.sleep(30)
        print("[INFO]: Sensor warm up finished.")


    def run(self):
        self.running = True

        try:
            while self.running:
                gas_state = GPIO.input(self.pin)

                if gas_state == GPIO.HIGH:
                    gas_start_time = None
                else:
                    if self.gas_start_time is None:
                        self.gas_start_time = time.time()
                    elif time.time() - self.gas_start_time > self.alarm_time:
                        print("[INFO]: Flamable gas detected")

                        alertings_configs = get_all_users_configs(self.db)
                        recipients_gas = []
                        for alerting_config in alertings_configs:
                            new_time_gas = None
                            if (time.time() - alerting_config.mailing_active_since_gas.timestamp() > 120):
                                recipients_gas.append(alerting_config.id)
                                new_time_gas = time.time()
                            update_times(self.db, alerting_config.id, None, new_time_gas)
                        if len(recipients_gas) > 0:
                            send_email(os.getenv("MAIL_LOGIN"), os.getenv("MAIL_PASSWORD"), recipients_gas,
                                   "Gas detected", "Your RaspberryPi device with gas sensor, detected a flameable gas present !")
                            recipients_gas.clear()
                        self.gas_start_time = None
                time.sleep(1)
        except KeyboardInterrupt:
            GPIO.cleanup()

    def stop(self):
        self.running = False
        GPIO.cleanup()


if __name__ == "__main__":
    gas = GasSensor(23)
    gas.setup()
    gas.run()