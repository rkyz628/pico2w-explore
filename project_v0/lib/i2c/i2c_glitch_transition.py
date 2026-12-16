import time
import urandom
from machine import SoftI2C, Pin
import ssd1306
from i2c.i2c_oled import get_oled_params

def authenticating_loop(oled):
    

def glitch_loop(oled,time_limit=1):
    display_glitch = True
    start = time.ticks_ms()
    
    while display_glitch:
        oled.fill(0)
        # 1. Horizontal scanline bars of varying thickness
        for _ in range(urandom.getrandbits(3) + 2):
            y = urandom.getrandbits(6)
            h = (urandom.getrandbits(3) % 5) + 1
            x = (urandom.getrandbits(5) % 24) - 12
            w = 128 - (urandom.getrandbits(5) % 30)
            oled.fill_rect(x, y, w, h, 1)

        # 2. Cutout blocks (erasing chunks out of the bars for a torn look)
        for _ in range(4):
            cx = urandom.getrandbits(7)
            cy = urandom.getrandbits(6)
            cw = (urandom.getrandbits(5) % 25) + 4
            ch = (urandom.getrandbits(3) % 6) + 2
            oled.fill_rect(cx, cy, cw, ch, 0)

        # 3. High-density TV static / snow pixels
        for _ in range(65):
            oled.pixel(urandom.getrandbits(7), urandom.getrandbits(6), 1)

        oled.show()
        
        # Variable frame timing makes the glitch feel erratic instead of robotic
        time.sleep_ms((urandom.getrandbits(4) * 5) + 15)
        seconds = time.ticks_diff(time.ticks_ms(), start) // 1000
        if time_limit == seconds:
            display_glitch = False
            oled.fill(0)
            oled.show()
            print("finished")

def authenticate_loop(oled):
    # Dot properties
    y_dot = 25
    size = 3       # 3x3 pixel dot

    while True:
        
        oled.fill(0)  # Clear previous frame
        oled.text("Connecting", 7, 10, 1)
        oled.show()
        
        # Draw dot and refresh screen
        x_dot = 10
        for i in range (3):
            oled.fill_rect(x_dot, y_dot, size, size, 1)
            oled.show()
            x_dot += 10
            time.sleep(0.5)


            
if __name__ == "__main__":
    i2c,oled = get_oled_params()
    glitch_loop(oled,3)