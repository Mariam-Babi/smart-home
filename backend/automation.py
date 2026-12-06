"""
Automation engine: the "smart" part.

Rules (all configurable in config/devices.json -> "automation"):

  1. Presence detected          -> light ON
  2. No presence for N seconds  -> light OFF and fan OFF
  3. Temperature >= fan_on_temp and someone is there -> fan ON
  4. Temperature <= fan_off_temp                      -> fan OFF
     (two different thresholds = hysteresis, so the fan doesn't flicker
      on and off around a single value)
  5. Manual override: if YOU command a device (voice or text),
     automation leaves that device alone for `manual_override_s` seconds.
"""

import threading
import time

from mqtt_client import publish
from home_state import CONFIG, state, on_change


cfg = CONFIG["automation"]

_enabled = cfg.get("enabled", True)
_manual_until = {}      # device -> timestamp until which automation is paused
_last_sent = {}         # device -> (action, timestamp), prevents command spam
_started = False


def is_enabled():
    return _enabled


def set_enabled(value: bool):
    global _enabled
    _enabled = value

    if value:
        _manual_until.clear()   # automation takes full control again
        evaluate()

    print(f"[AUTO] automatic mode {'ON' if value else 'OFF'}")


def mark_manual(device_name: str):
    """Called when the user controls a device by hand."""
    _manual_until[device_name] = time.time() + cfg["manual_override_s"]


def _is_overridden(device_name: str, now: float) -> bool:
    return now < _manual_until.get(device_name, 0)


def _set(device_name: str, action: str, reason: str):
    # Already in the right state? Do nothing.
    if state["devices"].get(device_name) == action:
        return

    # Same command sent very recently? Wait for the ESP to confirm.
    last = _last_sent.get(device_name)
    if last and last[0] == action and time.time() - last[1] < 3:
        return

    publish(CONFIG["devices"][device_name]["topic"], action.upper())
    _last_sent[device_name] = (action, time.time())

    print(f"[AUTO] {device_name} -> {action} ({reason})")


def evaluate():
    if not _enabled:
        return

    now = time.time()

    present = state["presence"]
    absent_for = now - state["last_motion"]
    temperature = state["temperature"]

    light = cfg.get("light_device")
    fan = cfg.get("fan_device")

    room_empty = (not present) and absent_for > cfg["absence_timeout_s"]

    # ---- Light ----
    if light and not _is_overridden(light, now):

        if present and cfg.get("light_on_presence", True):
            _set(light, "on", "presence detected")

        elif room_empty:
            _set(light, "off", f"nobody for {int(absent_for)}s")

    # ---- Fan ----
    if fan and not _is_overridden(fan, now):

        if room_empty:
            _set(fan, "off", f"nobody for {int(absent_for)}s")

        elif temperature is not None:

            if temperature >= cfg["fan_on_temp"] and present:
                _set(fan, "on", f"{temperature}C is hot and someone is here")

            elif temperature <= cfg["fan_off_temp"]:
                _set(fan, "off", f"{temperature}C is cool enough")


def _loop():
    # Timeouts (like "nobody for 30s") need a clock, not just events
    while True:
        time.sleep(2)
        try:
            evaluate()
        except Exception as e:
            print("Automation error:", e)


def start():
    global _started

    if _started:
        return

    _started = True

    on_change(evaluate)

    threading.Thread(target=_loop, daemon=True).start()