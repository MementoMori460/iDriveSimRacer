import random
import sys
import time

from win_serial import WinSerial, find_arduino_port

BAUD_RATE = 115200


def generate_telemetry(port: str):
    gear = 1
    speed = 0
    rpm = 800
    max_rpm = 8000
    lap = 1
    pit = 0

    print(f"Connecting to {port}...")
    try:
        with WinSerial(port, BAUD_RATE, timeout=0.2) as ser:
            time.sleep(1.5)
            print("Connected! Simulating Race (Ctrl+C to stop)...")

            while True:
                if pit == 0:
                    rpm += 200 + random.randint(0, 50)
                    speed += 2

                    if rpm > 7900:
                        rpm = 5500
                        gear += 1
                        if gear > 6:
                            gear = 6
                else:
                    rpm = 4000 + random.randint(-100, 100)
                    speed = 60
                    gear = 1

                if speed > 280:
                    speed = 60
                    gear = 2
                    rpm = 4000
                    pit = 1
                elif pit == 1 and random.randint(0, 20) == 5:
                    pit = 0

                data = (
                    f"|G:{gear}|S:{speed}|C:1:24.50|L:1:25.00|BS:1:23.00|D:-0.45|"
                    f"T:2|F:54.0|M:1|A:3|LP:{lap}|"
                    f"R:{rpm}|MR:{max_rpm}|P:{pit}|GR:1\n"
                )

                ser.write_line(data)
                print(f"Sent: RPM={rpm} GEAR={gear} SPD={speed} PIT={pit}")
                time.sleep(0.05)  # 20Hz Simulation

    except KeyboardInterrupt:
        print("\nStopped.")
    except Exception as e:
        print(f"Error: {e}")
        print("Check your COM Port Name or close SimHub/iDrive Configurator first.")


if __name__ == "__main__":
    target_port = sys.argv[1] if len(sys.argv) > 1 else find_arduino_port("COM7")
    generate_telemetry(target_port)
