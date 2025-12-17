import RPi.GPIO as GPIO
import time
import os
from dotenv import load_dotenv
from alert_mailer import send_email
from database import SessionLocal
from crud import get_all_users_configs, update_times, get_alarm_time_flame

load_dotenv()

class FlameSensor:
    def __init__(self, pin):
        self.pin = pin
        self.running = False
        self.flame_start_time = None
        self.db = SessionLocal()
        self.alarm_time = get_alarm_time_flame(self.db, 1)

    def setup(self):
        GPIO.setup(self.pin, GPIO.IN)

    def run(self):
        self.running = True

        try:
            while self.running:
                flame_state = GPIO.input(self.pin)

                if flame_state == GPIO.HIGH:
                    self.flame_start_time = None
                else:
                    if self.flame_start_time is None:
                        self.flame_start_time = time.time()
                    elif time.time() - self.flame_start_time > self.alarm_time:
                        print("[INFO]: Flame present => Fire detected.")

                        alerting_configs = get_all_users_configs(self.db)
                        recipients_flame = []
                        for alerting_config in alerting_configs:
                            new_time_flame = None
                            if (time.time() - alerting_config.mailing_active_since_flame.timestamp() > 120):
                                recipients_flame.append(alerting_config.id)
                                new_time_flame = time.time()
                            update_times(self.db, alerting_config.id, new_time_flame)
                        if len(recipients_flame) > 0:
                            send_email(os.getenv("MAIL_LOGIN"), os.getenv("MAIL_PASSWORD"), recipients_flame,
                                       "Flame detected", "Your RaspberryPi device with flame sensor, detected a flame present !")
                            recipients_flame.clear()
                        self.flame_start_time = None
                time.sleep(1)
        except KeyboardInterrupt:
            GPIO.cleanup()

    def stop(self):
        self.running = False
        GPIO.cleanup()


if __name__ == "__main__":
    flame = FlameSensor(7)
    flame.setup()
    flame.run()