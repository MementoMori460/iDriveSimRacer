import serial
import time
import random

# CONFIGURATION
SERIAL_PORT = '/dev/cu.usbmodemHIDPC1' 
BAUD_RATE = 115200

def generate_telemetry():
    gear = 1
    speed = 0
    rpm = 800
    max_rpm = 8000
    lap = 1
    pit = 0
    
    print(f"Connecting to {SERIAL_PORT}...")
    try:
        ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
        time.sleep(2) # Arduino reset suresi
        print("Connected! Simulating Race...")
        
        while True:
            # Simulate Acceleration
            if pit == 0:
                rpm += 200 + random.randint(0, 50)
                speed += 2
                
                # Shift Gear
                if rpm > 7900:
                    rpm = 5500
                    gear += 1
                    if gear > 6: gear = 6
            else:
                # Pit Limiter Mode
                rpm = 4000 + random.randint(-100, 100)
                speed = 60
                gear = 1

            # Decelerate / Reset randomly
            if speed > 280:
                speed = 60
                gear = 2
                rpm = 4000
                pit = 1 # Enter Pit temporarily
            elif pit == 1 and random.randint(0, 20) == 5:
                pit = 0 # Exit Pit

            # Data Formatting
            # G:Gear|S:Speed|C:Current|L:Last|BS:Best|D:Delta|T:TC|F:Bias|M:Map|A:ABS|LP:Lap|R:RPM|MR:MaxRPM|P:Pit
            
            data = (
                f"G:{gear}|S:{speed}|C:1:24.50|L:1:25.00|BS:1:23.00|D:-0.45|"
                f"T:2|F:54.0|M:1|A:3|LP:{lap}|"
                f"R:{rpm}|MR:{max_rpm}|P:{pit}\n"
            )
            
            ser.write(data.encode())
            print(f"Sent: RPM={rpm} GEAR={gear} PIT={pit}")
            
            time.sleep(0.05) # 20Hz Simulation

    except Exception as e:
        print(f"Error: {e}")
        print("Check your Serial Port Name!")

if __name__ == "__main__":
    generate_telemetry()
