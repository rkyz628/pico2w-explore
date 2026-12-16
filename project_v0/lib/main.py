from machine import Pin
from time import sleep
import urequests
from wifi_config import SSID, wifi_password
from blink import blinking

def menu_on_off():
    print("Quit, Y/N:")
# while True:
#     led = Pin(0, Pin.OUT)  # GP15
#     led.value(1)

#     menu_on_off()
#     user_input = input("")
#     if user_input.lower() == "y":
#         led.value(0)
#         break
blinking()
# print(SSID)
# url = "https://api-open.data.gov.sg/v2/real-time/api/air-temperature"
# response = urequests.get(url)
