from identify_i2c import scan_device, i2c
from machine import Pin, SoftI2C
import ssd1306

scan_device()

oled = ssd1306.SSD1306_I2C(128, 64, i2c)
oled.fill(0)
oled.text("Hello Pico 2 W! test", 0, 0)
oled.show()
