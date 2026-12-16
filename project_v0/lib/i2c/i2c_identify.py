from machine import Pin, SoftI2C

i2c = SoftI2C(sda=Pin(0), scl=Pin(1), freq=100000)   # bus 0, GP0/GP1

def scan_device():
    devices = i2c.scan()
    if devices:
        for d in devices:
            print("Found device at", hex(d))
        devices_hex = [hex(d) for d in devices]
        devices_dict = dict(zip(devices_hex,devices))
    else:
        print("No I2C devices found — check wiring")
    

if __name__ == "__main__":
    device_dict = scan_device()
    