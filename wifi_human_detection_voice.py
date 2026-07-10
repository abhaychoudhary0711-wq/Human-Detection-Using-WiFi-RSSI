import pywifi
import time
import csv
import statistics
import pyttsx3
from collections import deque
from datetime import datetime

# ------------------- CONFIG -------------------
target_ssid = "iQOO Neo 10R"   # Change this to your Wi-Fi name
WINDOW_SIZE = 10               # number of past readings to analyze
THRESHOLD = 3                  # std-dev threshold (dBm) - tune this yourself
SCAN_DELAY = 2                 # seconds between scans
# ------------------------------------------------

# Text-to-speech function
# NOTE: On Windows, reusing one pyttsx3 engine across a loop often stops
# speaking after the first call. Creating a fresh engine each time fixes this.
def speak(text):
    engine = pyttsx3.init()
    engine.setProperty("rate", 170)    # speaking speed
    engine.setProperty("volume", 1.0)  # max volume
    engine.say(text)
    engine.runAndWait()
    engine.stop()

wifi = pywifi.PyWiFi()
iface = wifi.interfaces()[0]

window = deque(maxlen=WINDOW_SIZE)

# Create/open CSV file for logging
file = open("wifi_rssi_data.csv", "a", newline="")
writer = csv.writer(file)
writer.writerow(["Time", "SSID", "RSSI", "StdDev", "Status"])

print("Wi-Fi Human Detection Started")
print(f"Target network: {target_ssid}")
print(f"Threshold: {THRESHOLD} dBm | Window size: {WINDOW_SIZE}")
print("Press Ctrl + C to stop\n")

try:
    while True:
        iface.scan()
        time.sleep(SCAN_DELAY)
        results = iface.scan_results()

        found = False

        for network in results:
            if network.ssid == target_ssid:
                found = True
                rssi = network.signal
                current_time = datetime.now().strftime("%H:%M:%S")

                window.append(rssi)

                status = "Collecting..."
                std_dev = 0

                if len(window) == WINDOW_SIZE:
                    std_dev = statistics.stdev(window)
                    if std_dev > THRESHOLD:
                        status = "MOVEMENT DETECTED"
                    else:
                        status = "No movement"

                print(f"Time: {current_time} | SSID: {network.ssid:15} | "
                      f"RSSI: {rssi:4} dBm | StdDev: {std_dev:5.2f} | {status}")

                writer.writerow([current_time, network.ssid, rssi,
                                  round(std_dev, 2), status])
                file.flush()

                # ---------- Voice alert: speaks every cycle ----------
                if status == "MOVEMENT DETECTED":
                    speak("Movement detected")
                elif status == "No movement":
                    speak("No movement detected")
                # ------------------------------------------------------

                break

        if not found:
            print("Wi-Fi not found")

except KeyboardInterrupt:
    print("\nData collection stopped")

finally:
    file.close()
