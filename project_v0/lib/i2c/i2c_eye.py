
import math, time
from machine import Pin, SoftI2C
try:
    import random
except ImportError:
    import urandom as random
from ssd1306 import SSD1306_I2C
from i2c.i2c_oled import get_oled_params
from i2c.i2c_glitch_transition import glitch_loop
from i2c.i2c_text import display_text

EYE_W, EYE_H, RADIUS, GAP, EYE_Y = 17, 31, 15, 27, 0
CYCLOPS, PUPIL, PUPIL_R = False, False, 6
BLINK_MS = 2800  # 0 = never blink
LOOK_AROUND, LOOK_X, LOOK_Y = True, 12, 4
BOB, SPEED = 1, 1
TOUCH = None
button = Pin(16, Pin.IN, Pin.PULL_UP)
# width%, height%, top lid%, inner lid%, outer lid%, bottom lid%, left eye%, right eye%, heart
MOODS = [
    (100, 100, 0, 0, 0, 0, 100, 100, 0),  # neutral
    (100, 100, 0, 0, 0, 45, 100, 100, 0),  # happy
    (100, 95, 0, 50, 0, 0, 100, 100, 0),  # angry
    (100, 90, 0, 0, 45, 0, 100, 100, 0),  # sad
    (112, 120, 0, 0, 0, 0, 100, 100, 0),  # surprised
    (100, 100, 40, 0, 0, 20, 100, 100, 0),  # suspicious
    (100, 100, 62, 0, 0, 0, 100, 100, 0),  # sleepy
    (100, 100, 0, 0, 0, 0, 100, 100, 100),  # love
    (100, 100, 0, 30, 0, 0, 75, 112, 0),  # confused
]
SEQ = [(0, 3000), (1, 2500), (4, 2500), (1, 3000)]  # (mood index, ms)

def I(v):
    return int(math.floor(v + 0.5))

def tdiv(a, b):
    q = abs(a) // abs(b)
    return q if (a >= 0) == (b > 0) else -q

def frect(x, y, w, h, c):
    if x < 0: w += x; x = 0
    if y < 0: h += y; y = 0
    if x + w > W: w = W - x
    if y + h > H: h = H - y
    if w > 0 and h > 0: oled.fill_rect(x, y, w, h, c)

def circle_helper(x0, y0, r, corners, delta, c):
    f = 1 - r; ddx = 1; ddy = -2 * r; x = 0; y = r; px = x; py = y
    delta += 1
    while x < y:
        if f >= 0:
            y -= 1; ddy += 2; f += ddy
        x += 1; ddx += 2; f += ddx
        if x < y + 1:
            if corners & 1: oled.vline(x0 + x, y0 - y, 2 * y + delta, c)
            if corners & 2: oled.vline(x0 - x, y0 - y, 2 * y + delta, c)
        if y != py:
            if corners & 1: oled.vline(x0 + py, y0 - px, 2 * px + delta, c)
            if corners & 2: oled.vline(x0 - py, y0 - px, 2 * px + delta, c)
            py = y
        px = x

def fcircle(x, y, r, c):
    if x < 0 or y < 0 or r < 1: return
    oled.vline(x, y - r, 2 * r + 1, c)
    circle_helper(x, y, r, 3, 0, c)

def frrect(x, y, w, h, r, c):
    if x < 0: w += x; x = 0
    if y < 0: h += y; y = 0
    if w <= 0 or h <= 0: return
    m = tdiv(min(w, h) - 2, 2)
    if r > m: r = m
    if r < 1:
        frect(x, y, w, h, c); return
    oled.fill_rect(x + r, y, w - 2 * r, h, c)
    circle_helper(x + w - r - 1, y + r, r, 1, h - 2 * r - 1, c)
    circle_helper(x + r, y + r, r, 2, h - 2 * r - 1, c)

def ftri(x0, y0, x1, y1, x2, y2, c):
    if y0 > y1: y0, y1, x0, x1 = y1, y0, x1, x0
    if y1 > y2: y1, y2, x1, x2 = y2, y1, x2, x1
    if y0 > y1: y0, y1, x0, x1 = y1, y0, x1, x0
    if y0 == y2:
        a = min(x0, x1, x2); b = max(x0, x1, x2)
        oled.hline(a, y0, b - a + 1, c); return
    dx01 = x1 - x0; dy01 = y1 - y0; dx02 = x2 - x0; dy02 = y2 - y0; dx12 = x2 - x1; dy12 = y2 - y1
    sa = 0; sb = 0
    last = y1 if y1 == y2 else y1 - 1
    y = y0
    while y <= last:
        a = x0 + tdiv(sa, dy01); b = x0 + tdiv(sb, dy02); sa += dx01; sb += dx02
        if a > b: a, b = b, a
        oled.hline(a, y, b - a + 1, c); y += 1
    sa = dx12 * (y - y1); sb = dx02 * (y - y0)
    while y <= y2:
        a = x1 + tdiv(sa, dy12); b = x0 + tdiv(sb, dy02); sa += dx12; sb += dx02
        if a > b: a, b = b, a
        oled.hline(a, y, b - a + 1, c); y += 1

def heart(cx, cy, s):
    R = max(2, s // 4)
    fcircle(cx - R, cy - R // 2, R, 1)
    fcircle(cx + R, cy - R // 2, R, 1)
    ftri(cx - 2 * R, cy - R // 2, cx + 2 * R, cy - R // 2, cx, cy + R * 3 // 2, 1)

def draw_eyes(cur, gx, gy, bf, bob):
    for e in range(1 if CYCLOPS else 2):
        sc = 1.0 if CYCLOPS else (cur[6] if e == 0 else cur[7]) / 100
        w = EYE_W * cur[0] / 100
        h = EYE_H * cur[1] / 100 * sc * bf
        off = 0 if CYCLOPS else GAP / 2 + EYE_W / 2
        cx = W / 2 + (-off if e == 0 else off) + gx
        cy = H / 2 + EYE_Y + gy + bob
        wi = I(w); hi = max(1, I(h))
        x = I(cx - w / 2); y = I(cy - h / 2)
        if cur[8] > 50:
            heart(I(cx), I(cy), wi); continue
        frrect(x, y, wi, hi, RADIUS, 1)
        if PUPIL: fcircle(I(cx + gx * 0.6), I(cy + gy * 0.6), PUPIL_R, 0)
        if cur[3] > 1:
            ih = I(hi * cur[3] / 100)
            if e == 0: ftri(x - 1, y - 1, x + wi, y - 1, x + wi, y - 1 + ih, 0)
            else: ftri(x + wi, y - 1, x - 1, y - 1, x - 1, y - 1 + ih, 0)
        if cur[4] > 1:
            oh = I(hi * cur[4] / 100)
            if e == 0: ftri(x + wi, y - 1, x - 1, y - 1, x - 1, y - 1 + oh, 0)
            else: ftri(x - 1, y - 1, x + wi, y - 1, x + wi, y - 1 + oh, 0)
        th = I(hi * cur[2] / 100)
        if th > 0: frect(x - 1, y - 1, wi + 2, th + 1, 0)
        bh = I(hi * cur[5] / 100)
        if bh > 0:
            bw = wi + 4; bhh = hi + bh
            frrect(x - 2, y + hi - bh, bw, bhh, min(bw, bhh) // 2, 0)

def robot_eye(display):
    
    global W,H,oled
    oled = display
    W,H = display.width, display.height
    
    cur = list(MOODS[SEQ[0][0]])
    gx = gy = tgx = tgy = 0.0
    seq_i = 0
    now = time.ticks_ms()
    seq_start = now; next_blink = now + 1000; next_look = now + 800; react_until = 0
    blinking = False; blink_start = 0

    while True:
        now = time.ticks_ms()
        if TOUCH and TOUCH.value(): react_until = now + 2000
        if time.ticks_diff(react_until, now) > 0:
            m = 1
        else:
            if len(SEQ) > 1 and time.ticks_diff(now, seq_start) >= int(SEQ[seq_i][1] / SPEED):
                seq_i = (seq_i + 1) % len(SEQ); seq_start = now
            m = SEQ[seq_i][0]
        k = min(1, 0.22 * SPEED)
        for i in range(9): cur[i] += (MOODS[m][i] - cur[i]) * k
        if LOOK_AROUND and time.ticks_diff(now, next_look) >= 0:
            if random.getrandbits(8) % 10 < 3: tgx = tgy = 0
            else:
                tgx = random.getrandbits(8) % (2 * LOOK_X + 1) - LOOK_X
                tgy = random.getrandbits(8) % (2 * LOOK_Y + 1) - LOOK_Y
            next_look = now + int((1200 + random.getrandbits(12) % 2300) / SPEED)
        gx += (tgx - gx) * k; gy += (tgy - gy) * k
        bf = 1.0
        if BLINK_MS > 0:
            if not blinking and time.ticks_diff(now, next_blink) >= 0:
                blinking = True; blink_start = now
            if blinking:
                ph = time.ticks_diff(now, blink_start) / (150 / SPEED)
                if ph >= 1:
                    blinking = False
                    next_blink = now + int((BLINK_MS * 6 // 10 + random.getrandbits(16) % (BLINK_MS * 8 // 10 + 1)) / SPEED)
                else:
                    bf = 1 - 0.9 * math.sin(math.pi * ph)
        bob = BOB * math.sin(now * 0.0025 * SPEED)
        oled.fill(0)
        draw_eyes(cur, gx, gy, bf, bob)
        oled.show()
        time.sleep_ms(max(0, 33 - time.ticks_diff(time.ticks_ms(), now)))
        
        if button.value() == 0:
            print("Button pressed!")
            time.sleep(0.3)
            break
        
if __name__ == "__main__":
    i2c,oled = get_oled_params()
    robot_eye(oled)        
