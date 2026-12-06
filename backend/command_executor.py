import time

from mqtt_client import publish
from validation.validator import validate_command
from home_state import CONFIG, state
import automation


AUTO = CONFIG["automation"]


def _name(device: str) -> str:
    return device.replace("_", " ")


def _ok(message):
    return {"success": True, "message": message}


def _fail(message):
    return {"success": False, "message": message}


def execute(command):

    valid, reason = validate_command(command)

    if not valid:
        return _fail(reason)

    intent = command.intent

    # ---------- Control a device ----------
    if intent == "set_device_state":

        device = CONFIG["devices"][command.device]

        publish(device["topic"], command.action.upper())

        # You took manual control: automation leaves this device alone for a while
        automation.mark_manual(command.device)

        message = f"{_name(command.device)} turned {command.action}"

        if automation.is_enabled():
            minutes = AUTO["manual_override_s"] // 60
            message += f" (automation paused for it for {minutes} min)"

        return _ok(message)

    # ---------- Automatic mode on/off ----------
    if intent == "set_auto_mode":

        if command.action is None:
            return _fail("Do you want automatic mode on or off?")

        automation.set_enabled(command.action == "on")

        return _ok(f"Automatic mode is now {command.action}")

    # ---------- Device status ----------
    if intent == "get_device_state":

        if command.device and command.device not in CONFIG["devices"]:
            return _fail(f"Unknown device: {command.device}")

        names = [command.device] if command.device else list(CONFIG["devices"])

        parts = []
        for name in names:
            current = state["devices"].get(name)
            parts.append(f"{_name(name)} is {current or 'unknown'}")

        return _ok(", ".join(parts))

    # ---------- Temperature ----------
    if intent == "get_temperature":

        t = state["temperature"]

        if t is None:
            return _fail("I have no temperature reading yet.")

        if t >= AUTO["fan_on_temp"]:
            verdict = "that's high"
        elif t <= 18:
            verdict = "that's low"
        else:
            verdict = "that's comfortable"

        return _ok(f"The temperature is {t:.1f} C, {verdict}.")

    # ---------- Humidity ----------
    if intent == "get_humidity":

        h = state["humidity"]

        if h is None:
            return _fail("I have no humidity reading yet.")

        if h >= 70:
            verdict = "that's humid"
        elif h <= 30:
            verdict = "that's dry"
        else:
            verdict = "that's normal"

        return _ok(f"The humidity is {h:.0f}%, {verdict}.")

    # ---------- Presence ----------
    if intent == "get_presence":

        if state["presence"]:
            return _ok("Yes, motion is detected right now.")

        seconds = int(time.time() - state["last_motion"])

        return _ok(f"No motion detected for {seconds} seconds.")

    return _fail("I don't know how to do that yet.")