import time
import urandom
from machine import SoftI2C, Pin
import ssd1306

# Custom libraries for display
from i2c.i2c_glitch_transition import glitch_loop
from i2c.i2c_eye import robot_eye
from i2c.i2c_text import display_text
from i2c.i2c_oled import get_oled_params

i2c, oled = get_oled_params()

display_visual = True
button = Pin(16, Pin.IN, Pin.PULL_UP)

while display_visual:
    robot_eye(oled)
    glitch_loop(oled,1)
    display_text(oled,"Test",3)
    glitch_loop(oled,1)
    

    
