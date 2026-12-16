import network, socket, time
import wifi_config
import urequests


SSID = wifi_config.SSID
PASSWORD = wifi_config.password
PI_IP = "192.168.1.50"     # your Pi's IP (run `hostname -I` on the Pi)

wlan = network.WLAN(network.STA_IF)
wlan.active(True)
wlan.connect(SSID, PASSWORD)

timeout = 30
waited = 0

while not wlan.isconnected():
    print("connecting...")
    time.sleep(1)
    waited += 1

print("Connected:", wlan.ifconfig()[0])

# Download for 
import mip
mip.install("ssd1306")


# addr = socket.getaddrinfo(PI_IP, 5000)[0][-1]
# 
# while True:
#     text = input("Type a message (or 'quit'): ")
#     if text == "quit":
#         break
#     s = socket.socket()
#     s.connect(addr)
#     s.send(text.encode())
#     print("Pi replied:", s.recv(64))
#     s.close()
#     
    
    