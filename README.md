# IoT Fire and Smoke Detection
ESP32 (MicroPython) reads MQ-2, flame and DHT11 sensors, sounds a buzzer on fire or smoke, and sends live data over WiFi to a Python laptop dashboard.

## Demo
![Demo setup](IMG_20261230_120446.jpg)

![Circuit](IMG_20261230_120429.jpg)

## Parts
ESP32, MQ-2 sensor, flame sensor, DHT11, buzzer, breadboard

## Wiring
MQ-2: GPIO34, Flame: GPIO27, DHT11: GPIO4, Buzzer: GPIO25

## Run
1. Set your WiFi name and password in `main.py` and save it on the ESP32 using Thonny.
2. Note the IP address shown in Thonny.
3. Put that IP in `ESP32_IP` in `dashboard.py`.
4. Run `pip install requests`, then `python dashboard.py`.
