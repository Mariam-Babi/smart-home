import json
from pathlib import Path

from chatbot.schemas import DeviceCommand


BASE_DIR = Path(__file__).resolve().parents[2]
CONFIG_PATH = BASE_DIR / "config" / "devices.json"


with open(CONFIG_PATH, "r", encoding="utf-8") as f:
    CONFIG = json.load(f)


DEVICES = CONFIG["devices"]
INTENTS = set(CONFIG["intents"])
ACTIONS = set(CONFIG["actions"])


def validate_command(command: DeviceCommand):
    if command.intent not in INTENTS:
        return False, "Unknown intent"

    if command.intent == "set_device_state":

        if not command.device:
            return False, "Device is missing"

        if command.device not in DEVICES:
            return False, f"Unknown device: {command.device}"

        if not command.action:
            return False, "Action is missing"

        if command.action not in ACTIONS:
            return False, f"Invalid action: {command.action}"

    return True, "Valid command"