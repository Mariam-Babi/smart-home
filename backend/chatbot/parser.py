import json
from pathlib import Path

import requests


OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "qwen2.5:3b"


CONFIG_PATH = (
    Path(__file__).resolve().parents[2]
    / "config"
    / "devices.json"
)

with open(CONFIG_PATH, "r", encoding="utf-8") as f:
    CONFIG = json.load(f)


# The device list comes from devices.json, so the prompt never
# mentions a device that doesn't exist.
DEVICE_LIST = "\n".join(CONFIG["devices"].keys())


SYSTEM_PROMPT = """
You are an IoT command parser.

Your ONLY job is to convert the user's natural language
into a JSON command.

Available intents:

set_device_state     (turn a device on or off)
get_device_state     (ask if a device is on or off)
get_temperature      (ask about temperature)
get_humidity         (ask about humidity)
get_presence         (ask if someone is in the room)
set_auto_mode        (turn automatic mode on or off)

Available devices:

__DEVICES__

Available actions:

on
off

Rules:

There is only one light: bedroom_light.
If the user says "the light" or "the lamp", use bedroom_light.
Return ONLY valid JSON.
Never invent devices.
Never invent actions.
Never return explanations.

Examples:

User:
Turn off the light.

Output:
{"intent": "set_device_state", "device": "bedroom_light", "action": "off"}

User:
Turn on the fan.

Output:
{"intent": "set_device_state", "device": "fan", "action": "on"}

User:
Is the fan on?

Output:
{"intent": "get_device_state", "device": "fan"}

User:
Is the temperature high?

Output:
{"intent": "get_temperature", "room": "living_room"}

User:
How humid is it?

Output:
{"intent": "get_humidity", "room": "living_room"}

User:
Is anyone in the room?

Output:
{"intent": "get_presence", "room": "living_room"}

User:
Switch to automatic mode.

Output:
{"intent": "set_auto_mode", "action": "on"}

User:
I want manual control, stop the automation.

Output:
{"intent": "set_auto_mode", "action": "off"}
""".replace("__DEVICES__", DEVICE_LIST)


def parse_command(user_text: str):

    prompt = (
        SYSTEM_PROMPT
        + "\n\nUser:\n"
        + user_text
        + "\n\nOutput:\n"
    )

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL,
            "prompt": prompt,
            "stream": False,
            "format": "json",
            "options": {"temperature": 0}   # deterministic output
        },
        timeout=60
    )

    response.raise_for_status()

    data = response.json()

    return json.loads(data["response"])