from i2c.i2c_identify import scan_device
from time import sleep
from i2c.i2c_oled import get_oled_params

def display_text(display,i2c_text, sleep_time):
    oled = display
    oled.fill(0)
    oled.text(i2c_text, 0, 20)
    oled.show()
    sleep(sleep_time)
    oled.fill(0)
    oled.show()
    
if __name__ == "__main__":
    i2c,oled = get_oled_params()
    display_text(oled, "Main display", sleep_time = 3)