import network
import socket
import time
import machine
import dht
import ujson


# =========================================================
# WIFI SETTINGS
# =========================================================

WIFI_SSID = "YOUR_WIFI_NAME"
WIFI_PASSWORD = "YOUR_WIFI_PASSWORD"


# =========================================================
# PIN CONFIGURATION
# =========================================================

MQ2_PIN = 34
FLAME_PIN = 27
DHT_PIN = 4
BUZZER_PIN = 25


# =========================================================
# SENSOR SETTINGS
# =========================================================

# Most flame sensor modules give LOW when flame is detected.
FLAME_ACTIVE_LOW = True

# MQ-2 threshold is calculated from clean-air baseline.
# Increase this if false smoke alarms occur.
GAS_OFFSET = 500

# Temperature threshold
TEMP_THRESHOLD = 50.0


# =========================================================
# HARDWARE INITIALIZATION
# =========================================================

mq2 = machine.ADC(machine.Pin(MQ2_PIN))
mq2.atten(machine.ADC.ATTN_11DB)
mq2.width(machine.ADC.WIDTH_12BIT)

flame = machine.Pin(FLAME_PIN, machine.Pin.IN)

buzzer = machine.Pin(BUZZER_PIN, machine.Pin.OUT)
buzzer.value(0)

dht_sensor = dht.DHT11(machine.Pin(DHT_PIN))


# =========================================================
# WIFI
# =========================================================

wifi = network.WLAN(network.STA_IF)
wifi.active(True)


def connect_wifi():

    print("Connecting to Wi-Fi...")

    if wifi.isconnected():
        print("Already connected")
        print(wifi.ifconfig())
        return True

    wifi.connect(WIFI_SSID, WIFI_PASSWORD)

    timeout = 20

    while not wifi.isconnected() and timeout > 0:
        time.sleep(1)
        print(".", end="")
        timeout -= 1

    print()

    if wifi.isconnected():
        print("Wi-Fi connected!")
        print("IP address:", wifi.ifconfig()[0])
        return True

    print("Wi-Fi connection failed")
    return False


# =========================================================
# MQ-2 CALIBRATION
# =========================================================

def calibrate_mq2():

    print()
    print("====================================")
    print("MQ-2 CALIBRATION")
    print("Keep the sensor in clean air.")
    print("Do not expose it to smoke/gas.")
    print("====================================")

    total = 0
    samples = 50

    for i in range(samples):

        value = mq2.read()

        total += value

        if i % 5 == 0:
            print("Calibration sample:", i + 1)

        time.sleep_ms(200)

    baseline = total // samples

    print("MQ-2 baseline:", baseline)
    print("Smoke threshold:", baseline + GAS_OFFSET)
    print()

    return baseline


# =========================================================
# READ DHT11
# =========================================================

last_temperature = None
last_humidity = None


def read_dht():

    global last_temperature
    global last_humidity

    try:

        dht_sensor.measure()

        last_temperature = dht_sensor.temperature()
        last_humidity = dht_sensor.humidity()

    except Exception as e:

        print("DHT11 read error:", e)

    return last_temperature, last_humidity


# =========================================================
# FLAME SENSOR
# =========================================================

def flame_detected():

    value = flame.value()

    if FLAME_ACTIVE_LOW:
        return value == 0

    return value == 1


# =========================================================
# SYSTEM STATUS
# =========================================================

def get_status(gas_value, temperature, flame):

    smoke = gas_value >= gas_threshold

    high_temperature = False

    if temperature is not None:
        high_temperature = temperature >= TEMP_THRESHOLD

    # FIRE:
    # Actual flame detected
    #
    # SMOKE:
    # High MQ-2 reading
    #
    # HIGH TEMP:
    # High temperature
    #
    # SAFE:
    # None of the above

    if flame:
        return "FIRE"

    if smoke:
        return "SMOKE"

    if high_temperature:
        return "HIGH TEMP"

    return "SAFE"


# =========================================================
# BUZZER
# =========================================================

def update_buzzer(status):

    if status == "FIRE" or status == "SMOKE":

        buzzer.value(1)

    else:

        buzzer.value(0)


# =========================================================
# JSON RESPONSE
# =========================================================

def create_data():

    gas_value = mq2.read()

    temperature, humidity = read_dht()

    flame_state = flame_detected()

    status = get_status(
        gas_value,
        temperature,
        flame_state
    )

    update_buzzer(status)

    data = {
        "gas": gas_value,
        "temperature": temperature,
        "humidity": humidity,
        "flame": flame_state,
        "status": status,
        "ip": wifi.ifconfig()[0] if wifi.isconnected() else "Disconnected"
    }

    return data


# =========================================================
# HTTP SERVER
# =========================================================

def send_response(client, data):

    body = ujson.dumps(data)

    response = (
        "HTTP/1.1 200 OK\r\n"
        "Content-Type: application/json\r\n"
        "Access-Control-Allow-Origin: *\r\n"
        "Content-Length: {}\r\n"
        "Connection: close\r\n"
        "\r\n"
        "{}"
    ).format(len(body), body)

    client.send(response.encode())


def start_server():

    address = socket.getaddrinfo(
        "0.0.0.0",
        80
    )[0][-1]

    server = socket.socket()

    server.setsockopt(
        socket.SOL_SOCKET,
        socket.SO_REUSEADDR,
        1
    )

    server.bind(address)

    server.listen(1)

    server.settimeout(0.5)

    print("====================================")
    print("Web API started")
    print("Open this IP from your laptop:")
    print("http://{}".format(wifi.ifconfig()[0]))
    print("====================================")

    return server


# =========================================================
# MAIN PROGRAM
# =========================================================

print()
print("====================================")
print("ESP32 FIRE & SMOKE DETECTION")
print("====================================")

connect_wifi()

# Wait a little after Wi-Fi connection
time.sleep(2)

# MQ-2 baseline
mq2_baseline = calibrate_mq2()

gas_threshold = mq2_baseline + GAS_OFFSET

server = start_server()

last_read_time = 0
current_data = {
    "gas": 0,
    "temperature": None,
    "humidity": None,
    "flame": False,
    "status": "STARTING",
    "ip": "Starting"
}


while True:

    # Reconnect Wi-Fi if disconnected
    if not wifi.isconnected():

        print("Wi-Fi disconnected")

        connect_wifi()

    # Update sensor readings every 2 seconds
    current_time = time.ticks_ms()

    if time.ticks_diff(
        current_time,
        last_read_time
    ) >= 2000:

        current_data = create_data()

        last_read_time = current_time

        print(
            "Gas:",
            current_data["gas"],
            "| Temp:",
            current_data["temperature"],
            "| Humidity:",
            current_data["humidity"],
            "| Flame:",
            current_data["flame"],
            "| Status:",
            current_data["status"]
        )

    # Check for laptop request
    try:

        client, addr = server.accept()

        request = client.recv(1024)

        send_response(
            client,
            current_data
        )

        client.close()

    except OSError:

        pass

    except Exception as e:

        print("Server error:", e)

        try:
            client.close()
        except:
            pass
