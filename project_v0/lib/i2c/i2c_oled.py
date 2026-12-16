import time
import urandom
from machine import SoftI2C, Pin
import ssd1306

# Setup I2C (adjust pins/resolution for your board, e.g., 128x64 or 128x32)
def get_oled_params(gp_sda=0,gp_scl=1):
    W, H = 128, 64
    i2c = SoftI2C(sda=Pin(gp_sda), scl=Pin(gp_scl), freq=400000)
    oled = ssd1306.SSD1306_I2C(W, H, i2c)
    
    return i2c,oled

if __name__ == "__main__":
    print(get_oled_params())