from machine import Pin
from utime import sleep
from time import sleep

pin = Pin("LED", Pin.OUT)

def wifi_connected(status):
    print("Pico 2 W Wifi connection established")
    if status == "Main":
        pin.on()
        sleep(5)
    else:
        while True:
            pin.on()
    print("Disconnected.")
    

    
def wifi_failed(status):
    print("Pico 2 W Wifi connection failed")
    if status == "Main":
        for i in range(6):
            pin.on()
            sleep(0.5)
            pin.off()
            sleep(0.5)
    else:
        pin.on()
        sleep(0.5)
        pin.off()
        sleep(0.5)
        
    print("Disconnected.")

if __name__ == "__main__":
    wifi_connected("Main")
    wifi_failed("Main")

