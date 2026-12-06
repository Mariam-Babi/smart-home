from typing import Optional, Literal
from pydantic import BaseModel


class DeviceCommand(BaseModel):
    intent: Literal[
        "set_device_state",
        "get_device_state",
        "get_temperature",
        "get_humidity",
        "get_presence",
        "set_auto_mode"
    ]

    device: Optional[str] = None

    action: Optional[Literal["on", "off"]] = None

    room: Optional[str] = None