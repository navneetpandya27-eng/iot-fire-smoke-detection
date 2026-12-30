import tkinter as tk
from tkinter import ttk
import requests


# =========================================================
# ESP32 IP ADDRESS
# =========================================================

ESP32_IP = "192.168.1.105"

URL = "http://" + ESP32_IP


# =========================================================
# DASHBOARD
# =========================================================

root = tk.Tk()

root.title("IoT Fire & Smoke Detection System")

root.geometry("700x500")

root.resizable(False, False)


# =========================================================
# TITLE
# =========================================================

title = tk.Label(
    root,
    text="IoT FIRE & SMOKE DETECTION SYSTEM",
    font=("Arial", 20, "bold")
)

title.pack(pady=20)


# =========================================================
# STATUS
# =========================================================

status_label = tk.Label(
    root,
    text="STATUS: CONNECTING...",
    font=("Arial", 24, "bold")
)

status_label.pack(pady=20)


# =========================================================
# SENSOR FRAME
# =========================================================

frame = tk.Frame(root)

frame.pack(pady=10)


# Gas

gas_title = tk.Label(
    frame,
    text="Smoke / Gas",
    font=("Arial", 14, "bold")
)

gas_title.grid(
    row=0,
    column=0,
    padx=40,
    pady=10
)


gas_value = tk.Label(
    frame,
    text="--",
    font=("Arial", 22)
)

gas_value.grid(
    row=1,
    column=0,
    padx=40
)


# Temperature

temp_title = tk.Label(
    frame,
    text="Temperature",
    font=("Arial", 14, "bold")
)

temp_title.grid(
    row=0,
    column=1,
    padx=40
)


temp_value = tk.Label(
    frame,
    text="-- °C",
    font=("Arial", 22)
)

temp_value.grid(
    row=1,
    column=1,
    padx=40
)


# Humidity

humidity_title = tk.Label(
    frame,
    text="Humidity",
    font=("Arial", 14, "bold")
)

humidity_title.grid(
    row=0,
    column=2,
    padx=40
)


humidity_value = tk.Label(
    frame,
    text="-- %",
    font=("Arial", 22)
)

humidity_value.grid(
    row=1,
    column=2,
    padx=40
)


# =========================================================
# FLAME STATUS
# =========================================================

flame_label = tk.Label(
    root,
    text="Flame: --",
    font=("Arial", 16)
)

flame_label.pack(pady=20)


# =========================================================
# CONNECTION STATUS
# =========================================================

connection_label = tk.Label(
    root,
    text="ESP32: Connecting...",
    font=("Arial", 12)
)

connection_label.pack(pady=10)


# =========================================================
# UPDATE FUNCTION
# =========================================================

def update_dashboard():

    try:

        response = requests.get(
            URL,
            timeout=2
        )

        data = response.json()

        gas = data.get("gas")

        temperature = data.get("temperature")

        humidity = data.get("humidity")

        flame = data.get("flame")

        status = data.get("status")

        ip = data.get("ip")


        # -----------------------------
        # Sensor values
        # -----------------------------

        gas_value.config(
            text=str(gas)
        )


        if temperature is not None:

            temp_value.config(
                text=str(temperature) + " °C"
            )

        else:

            temp_value.config(
                text="-- °C"
            )


        if humidity is not None:

            humidity_value.config(
                text=str(humidity) + " %"
            )

        else:

            humidity_value.config(
                text="-- %"
            )


        # -----------------------------
        # Flame
        # -----------------------------

        if flame:

            flame_label.config(
                text="Flame: DETECTED"
            )

        else:

            flame_label.config(
                text="Flame: NOT DETECTED"
            )


        # -----------------------------
        # Main status
        # -----------------------------

        status_label.config(
            text="STATUS: " + str(status)
        )


        # -----------------------------
        # Connection
        # -----------------------------

        connection_label.config(
            text="ESP32: Connected | " + str(ip)
        )


    except Exception:

        status_label.config(
            text="STATUS: ESP32 DISCONNECTED"
        )

        connection_label.config(
            text="ESP32: Connection Error"
        )

    # Repeat every 1 second

    root.after(
        1000,
        update_dashboard
    )


# =========================================================
# START
# =========================================================

update_dashboard()

root.mainloop()
