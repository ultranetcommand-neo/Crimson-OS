"""CircuitPython Rev A demonstration, on Adafruit ESP32-S3 Feather #5477.
No biometric enrollment, network, secrets, or actuator authority.
"""
import time
import board
import digitalio
import adafruit_ssd1306
from rmo_core import parse_packet, led_ports, wrapped, FALLBACK, MAX_BYTES

RING_ADDR = 0x20
DISPLAY_ADDR = 0x3D  # set to actual module strap after I2C scan
i2c = board.I2C()
def write(reg, value):
    deadline = time.monotonic() + 1
    while not i2c.try_lock():
        if time.monotonic() >= deadline:
            raise RuntimeError("I2C lock timeout")
    try:
        i2c.writeto(RING_ADDR, bytes((reg,value)))
    finally:
        i2c.unlock()

def read(reg):
    deadline = time.monotonic() + 1
    while not i2c.try_lock():
        if time.monotonic() >= deadline:
            raise RuntimeError("I2C lock timeout")
    try:
        out = bytearray(1)
        i2c.writeto_then_readfrom(RING_ADDR, bytes((reg,)), out)
        return out[0]
    finally:
        i2c.unlock()

def ring(layer):
    a,b = led_ports(layer)
    write(0x14,a); write(0x15,b)
    if read(0x14) != a or read(0x15) != b:
        raise RuntimeError("ring latch readback")

# Requires a cold power-on reset of expander; this firmware never changes BANK.
ring(0)
write(0x00,0xC0); write(0x01,0xC0)
if read(0x00) != 0xC0 or read(0x01) != 0xC0:
    raise RuntimeError("ring direction readback")
display = adafruit_ssd1306.SSD1306_I2C(128,64,i2c,addr=DISPLAY_ADDR)
button = digitalio.DigitalInOut(board.D5)
button.switch_to_input(pull=digitalio.Pull.UP)
try:
    with open("/remnant.json","r") as f:
        mode, directives = parse_packet(f.read(MAX_BYTES+1))
except (OSError, ValueError):
    directives=FALLBACK
    mode="EMPTY"
index=0
def show():
    # Display demo status before ever turning on a layer LED.
    ring(0)
    display.fill(0)
    display.text("RMO | DEMO" if mode=="SYNTHETIC_DEMO" else "RMO | LOCAL NOTE" if mode=="UNVERIFIED_LOCAL_NOTE" else "RMO | EMPTY",0,0,1)
    display.text("UNVERIFIED / NO AUTH",0,9,1)
    for i,line in enumerate(wrapped(directives[index])[:5]):
        display.text(line,0,21+8*i,1)
    display.show()
    if mode=="SYNTHETIC_DEMO":
        ring(index+1)
try:
    show()
    while True:
        if not button.value:
            time.sleep(.04)
            if not button.value:
                index=(index+1)%len(directives)
                show()
                while not button.value:
                    time.sleep(.03)
                time.sleep(.04)
        time.sleep(.02)
finally:
    try:
        ring(0)
    except Exception:
        pass  # power cycle if the controller loses the bus; LEDs are not authority.
