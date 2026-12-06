"""
Home state: the backend's live picture of the house.

It listens to the MQTT topics published by the ESP8266
(temperature, humidity, presence, device states) and keeps
the latest values in the `state` dictionary.
Everything else (automation, voice answers) reads from here.
"""

import json
import time
from pathlib import Path

from mqtt_client import subscribe


CONFIG_PATH = (
    Path(__file__).resolve().parents[1]
    / "config"
    / "devices.json"
)

with open(CONFIG_PATH, "r", encoding="utf-8") as f:
    CONFIG = json.load(f)


state = {
    "temperature": None,       # degrees C
    "humidity": None,          # %
    "presence": False,         # True while the PIR sees motion
    "last_motion": time.time(),
    "devices": {name: None for name in CONFIG["devices"]},  # "on" / "off" / None
}

_listeners = []


def on_change(callback):
    """Call `callback()` every time something in the state changes."""
    _listeners.append(callback)


def _notify():
    for callback in _listeners:
        try:
            callback()
        except Exception as e:
            print("State listener error:", e)


def _on_temperature(topic, payload):
    try:
        state["temperature"] = float(payload)
    except ValueError:
        return
    _notify()


def _on_humidity(topic, payload):
    try:
        state["humidity"] = float(payload)
    except ValueError:
        return
    _notify()


def _on_presence(topic, payload):
    present = payload.strip().upper() == "ON"

    # Motion just stopped: remember when, to measure how long the room is empty
    if state["presence"] and not present:
        state["last_motion"] = time.time()

    if present:
        state["last_motion"] = time.time()

    state["presence"] = present
    _notify()


def _device_handler(name):
    def handler(topic, payload):
        state["devices"][name] = payload.strip().lower()
        _notify()
    return handler


def start():
    sensors = CONFIG["sensors"]

    subscribe(sensors["temperature"], _on_temperature)
    subscribe(sensors["humidity"], _on_humidity)
    subscribe(sensors["presence"], _on_presence)

    for name, device in CONFIG["devices"].items():
        if "state_topic" in device:
            subscribe(device["state_topic"], _device_handler(name))