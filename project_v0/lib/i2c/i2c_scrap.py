from machine import Pin, SoftI2C
import ssd1306
import time

# Initialize I2C (adjust pins for your specific board)
i2c = SoftI2C(scl=Pin(1), sda=Pin(0), freq=400000)
oled = ssd1306.SSD1306_I2C(128, 64, i2c)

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
