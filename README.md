# 🏠 Smart Home IoT System with AI Voice Assistant and Energy Management

> An intelligent Smart Home prototype combining IoT communication, voice-controlled automation, environmental monitoring, and energy-saving mechanisms.

## 📌 1. Project Overview

This project aims to design and develop an intelligent Smart Home system that allows users to monitor and control household devices through a chatbot and voice commands.

The system combines embedded systems, IoT communication, artificial intelligence, and automation to create a more convenient and energy-efficient home environment.

The main idea is to enable users to interact naturally with their home, for example:

- "Turn on the living room light."
- "Turn off the fan."
- "Is the light currently on?"
- "What is the current temperature?"
- "Is someone inside the house?"

In addition to manual control, the system includes an automatic energy-management mechanism that detects occupancy and controls electrical devices according to predefined conditions.

The project is organized around two complementary modules:

1. **Smart Home Control:** chatbot, voice commands, MQTT communication, and device management.
2. **Energy Management:** presence detection, environmental monitoring, and automatic device control.

---

## 🎯 2. Project Objectives

The main objectives are:

- Develop an IoT-based Smart Home prototype.
- Control electrical devices remotely through MQTT.
- Build a chatbot capable of understanding natural-language commands.
- Integrate speech-to-text to enable voice interaction.
- Convert natural-language requests into structured commands.
- Implement a validation layer before executing hardware actions.
- Monitor environmental conditions using sensors.
- Detect room occupancy using a PIR motion sensor.
- Reduce unnecessary energy consumption through automation.
- Develop a modular architecture that can be extended with additional devices.

---

## 🏗️ 3. System Architecture

The project follows a distributed architecture in which the Python backend handles user interaction and command processing, while the ESP8266 manages the physical devices and sensors.

### General architecture

```text
                 USER
                  |
          Voice / Text Command
                  |
                  v
        +----------------------+
        |  Voice Recognition   |
        |   Speech-to-Text     |
        +----------------------+
                  |
                  v
        +----------------------+
        |    AI Chatbot        |
        | Natural Language     |
        | Understanding        |
        +----------------------+
                  |
                  v
        +----------------------+
        | Structured Command   |
        | JSON Generation      |
        +----------------------+
                  |
                  v
        +----------------------+
        | Command Validation   |
        | Pydantic / Rules     |
        +----------------------+
                  |
                  v
        +----------------------+
        |   Python Backend     |
        |   MQTT Publisher     |
        +----------------------+
                  |
                  v
        +----------------------+
        |   Mosquitto Broker   |
        +----------------------+
                  |
               Wi-Fi
                  |
                  v
        +----------------------+
        |      ESP8266         |
        +----------------------+
           |       |       |
           v       v       v
          LED     FAN    Sensors
```

### Communication principle

The system uses MQTT as its communication protocol.

- The Python backend publishes commands.
- Mosquitto distributes messages.
- The ESP8266 subscribes to relevant topics.
- The ESP8266 executes the requested action.
- The ESP8266 can publish sensor measurements and device states back to the backend.

This architecture separates the chatbot logic from the hardware-control logic.

---

## 🔧 4. Hardware Components

The prototype uses the following components.

| Component | Role |
|---|---|
| ESP8266 | Main microcontroller and MQTT client |
| DHT11 | Temperature and humidity monitoring |
| PIR HC-SR501 | Motion and presence detection |
| LEDs | Simulation of smart home lighting |
| DC Fan | Simulation of a controllable household appliance |
| Relay Module | Electrical switching of the fan |
| Breadboard | Circuit prototyping |
| Jumper Wires | Electrical connections |
| DC Power Supply | Independent power source for the fan |

**Additional components for future improvements:**

- Energy measurement sensor (such as INA219 or an appropriate AC energy-monitoring module).
- Additional relay modules or suitable MOSFET drivers.
- Additional LEDs and current-limiting resistors.
- Suitable power supplies for each device.

### Component responsibilities

**ESP8266**

The main controller responsible for:
- Connecting to Wi-Fi.
- Communicating with the MQTT broker.
- Receiving commands.
- Controlling LEDs and the fan through a relay.
- Reading sensor data.
- Implementing local automation logic.


**DHT11**

Measures:
- Temperature.
- Relative humidity.

These measurements can be used to monitor indoor conditions and implement temperature-based fan automation.

**PIR HC-SR501**

Detects movement in its detection area.

It provides an occupancy-related signal to the ESP8266 and is used by the energy-management module.

**Relay and DC Fan**

The relay acts as an electrically controlled switch.

The ESP8266 controls the relay input, while the relay contacts switch the fan's separate power circuit.

The fan must use a suitable external power supply. It must never be powered directly from an ESP8266 GPIO pin.

---

## 💻 5. Software and Technologies

| Technology | Purpose |
|---|---|
| Python | Backend development |
| Arduino IDE | ESP8266 programming |
| C++ | Embedded programming |
| Mosquitto | MQTT broker |
| MQTT | IoT messaging protocol |
| Paho-MQTT | Python MQTT client |
| Ollama | Local LLM execution |
| Qwen 2.5 | Natural-language command interpretation |
| Pydantic | Structured command validation |
| Faster-Whisper | Speech-to-text |
| OpenWakeWord | Wake-word detection |
| Piper TTS | Text-to-speech |
| Wi-Fi | Wireless communication |
| JSON | Structured command representation |
| Wokwi | Virtual circuit simulation |

Some of these technologies are part of the planned architecture and are not necessarily integrated into the current hardware prototype yet.

---

## 📡 6. MQTT Communication

MQTT (Message Queuing Telemetry Transport) is a lightweight messaging protocol designed for communication between IoT devices.

It follows a publish/subscribe architecture.

### Why MQTT?

MQTT was selected because it:
- Uses lightweight messages.
- Works well with microcontrollers.
- Supports asynchronous communication.
- Separates publishers and subscribers through a broker.
- Is suitable for local IoT networks.

### Mosquitto Broker

Mosquitto acts as the central message broker.

The broker runs on the computer, while the ESP8266 connects to it through the local Wi-Fi network.

Example configuration:

```text
listener 1883 0.0.0.0
allow_anonymous true
```

This configuration allows connections through the computer's network interfaces.

For a development prototype, anonymous access can simplify testing. A production deployment should use authentication, appropriate access controls, and network security.

**Important:** The ESP8266 must use the computer's local IPv4 address, not `localhost`.

Example:

```cpp
const char* mqtt_server = "192.168.1.18";
```

The address above is an example and must be replaced with the computer's actual local IP address.

### MQTT Topics

The project uses a structured topic naming convention.

| Topic | Purpose |
|---|---|
| `home/livingroom/light1/set` | Control living room light |
| `home/livingroom/light1/state` | Report light state |
| `home/bedroom/light1/set` | Control bedroom light |
| `home/bedroom/light1/state` | Report bedroom light state |
| `home/livingroom/fan/set` | Control fan |
| `home/livingroom/fan/state` | Report fan state |
| `home/livingroom/temperature` | Publish temperature |
| `home/livingroom/humidity` | Publish humidity |
| `home/livingroom/presence` | Publish occupancy information |

The convention is:

- `/set`: command sent to a device.
- `/state`: state reported by a device.
- Sensor topics: measurements published by the microcontroller.

### MQTT Testing

Mosquitto provides two useful command-line tools:

**Subscribe to messages:**

```powershell
mosquitto_sub -h localhost -t "home/#" -v
```

**Publish a command:**

```powershell
mosquitto_pub -h localhost -t "home/livingroom/fan/set" -m "ON"
```

For communication through the computer's LAN IP:

```powershell
mosquitto_pub -h 192.168.1.18 -t "home/livingroom/fan/set" -m "OFF"
```

The broker must be running and listening on the appropriate network interface.

---

## 🤖 7. AI Chatbot and Natural-Language Processing

The chatbot is designed to allow users to control their home using ordinary language instead of manually sending MQTT messages.

### Processing pipeline

```text
User Request
     |
     v
Natural Language
     |
     v
LLM Interpretation
     |
     v
Structured JSON
     |
     v
Validation Layer
     |
     v
MQTT Command
     |
     v
ESP8266
```

### Example

User request:

```text
Turn off the living room fan.
```

Expected structured output:

```json
{
  "intent": "set_device_state",
  "device": "fan",
  "action": "off",
  "room": "living_room"
}
```

The backend interprets the request and converts it into a structured representation.

### Local LLM with Ollama

Ollama is intended to run a language model locally.

Proposed model:

```bash
ollama pull qwen2.5:3b
```

The model is used to interpret commands and generate structured JSON.

Using a local model provides an opportunity to experiment with AI-powered home automation without depending entirely on an external cloud API.

### Command Validation

A validation layer is essential because the language model should never directly control hardware.

Pydantic can validate the generated command.

Example:

```python
from typing import Optional, Literal
from pydantic import BaseModel

class DeviceCommand(BaseModel):

    intent: Literal[
        "set_device_state",
        "get_device_state",
        "get_temperature",
        "get_humidity",
        "get_presence"
    ]

    device: Optional[str] = None

    action: Optional[
        Literal["on", "off"]
    ] = None

    room: Optional[str] = None
```

The backend should additionally verify that:
- The requested device exists.
- The requested action is supported.
- The device is available.
- The command contains the required information.

Only valid commands are allowed to reach MQTT.

This approach separates natural-language interpretation from hardware execution and makes the system more reliable.

---

## 🎙️ 8. Voice Assistant

The voice interface is designed to let users control the Smart Home without typing.

### Voice processing pipeline

1. Detect a wake word.
2. Start recording the user's command.
3. Convert speech into text.
4. Interpret the text using the chatbot.
5. Generate a structured command.
6. Validate the command.
7. Publish the command through MQTT.
8. Execute the action on the ESP8266.
9. Generate a textual response.
10. Optionally convert the response into speech.

### Technologies

**OpenWakeWord**

Detects a predefined wake word and activates the voice interaction process.

**Faster-Whisper**

Converts recorded speech into text.

**Ollama / Qwen**

Interprets the recognized sentence and identifies the intended action.

**Piper TTS**

Converts the chatbot response into spoken audio.

### Example interaction

```text
User:
"Hey Home, turn on the light."

        |
        v

Wake Word Detection

        |
        v

Speech-to-Text

        |
        v

"Turn on the light"

        |
        v

AI Command Interpretation

        |
        v

JSON Validation

        |
        v

MQTT Publication

        |
        v

ESP8266 activates the LED

        |
        v

Chatbot:
"The light is now on."
```

---

## ⚡ 9. Energy Management Module

The second main module focuses on reducing unnecessary energy consumption.

The objective is to automate certain devices based on occupancy and environmental conditions.

### Presence Detection

The PIR HC-SR501 detects movement.

The ESP8266 uses the sensor signal to determine whether movement has been detected in the monitored area.

An absence timer is important because a person can remain still without generating a new motion event.

Therefore, the system should not immediately turn everything off after a short period without movement.

### Automatic Energy-Saving Logic

Proposed behavior:

```text
        Start
          |
          v
   Read PIR Sensor
          |
          v
   Movement detected?
       /       \
     YES        NO
      |          |
      v          v
 Reset timer   Check absence
      |          |
      v          v
 Keep required  Timeout reached?
 devices active    /    \
                 NO     YES
                  |       |
                  v       v
                Monitor  Turn off
                         unnecessary
                         devices
```

### Temperature-Based Fan Control

The DHT11 provides temperature and humidity readings.

A possible automation rule is:

- If someone is present and the temperature exceeds a configured threshold, activate the fan.
- If the room is unoccupied for the configured timeout, turn off the fan.
- If the temperature decreases below the chosen threshold, the system can deactivate automatic cooling.

The temperature threshold should be configurable.

### Energy Consumption Monitoring

An additional improvement is to measure actual electrical consumption using a suitable energy-monitoring sensor.

This would allow the system to:
- Monitor power consumption.
- Estimate energy usage.
- Compare consumption before and after automation.
- Display energy-saving statistics.

Actual consumption measurement requires an additional compatible sensor. It should not be confused with simply switching devices off automatically.



## 🔌 11. ESP8266 Pin Configuration

Proposed pin assignment:

| ESP8266 Pin | Component | Function |
|---|---|---|
| D1 | Relay IN | Fan control |
| D2 | LED 1 | Lighting simulation |
| D5 | DHT11 DATA | Temperature/humidity |
| D6 | PIR OUT | Motion detection |
| D7 | LED 2 | Second lighting simulation |

The actual wiring must account for the electrical requirements of each module.

### Relay Connections

For a compatible 5 V relay module:

| ESP8266 | Relay |
|---|---|
| VIN / 5 V | VCC |
| GND | GND |
| D1 | IN |

The relay contacts switch the fan's independent power circuit.

### Fan Connections

For a low-voltage DC fan:

```text
External power supply (+)
          |
          v
       Relay COM
          |
       Relay NO
          |
          v
        Fan (+)

External power supply (-)
          |
          v
        Fan (-)
```

The ESP8266 controls the relay but does not directly power the fan.

**Safety:** Do not connect a mains-powered 230 V fan to a breadboard or handle mains wiring without qualified supervision. Use a low-voltage DC fan for this prototype.

### LED Connections

Each LED requires its own appropriate current-limiting resistor.

A single resistor should not be shared between two independently controlled LEDs.

---

## 🧪 12. Development and Testing Process

The project is developed incrementally to make troubleshooting easier.

### Phase 1: Environment Setup

- Install Python.
- Install Arduino IDE.
- Install Mosquitto.
- Install the ESP8266 board package.
- Prepare the development environment.
- Test the ESP8266 connection to the computer.

### Phase 2: MQTT Broker Setup

- Start the Mosquitto broker.
- Test local MQTT publication and subscription.
- Configure the broker to listen on the network interface.
- Find the computer's local IPv4 address.
- Test communication using the computer's LAN IP.

### Phase 3: ESP8266 Programming

- Upload a basic sketch.
- Test Serial Monitor output.
- Configure Wi-Fi connectivity.
- Connect the ESP8266 to the MQTT broker.
- Subscribe to device-control topics.

### Phase 4: Hardware Integration

- Connect the LED.
- Test GPIO control.
- Connect the DHT11.
- Read temperature and humidity.
- Connect the PIR sensor.
- Test movement detection.
- Integrate the relay and DC fan.
- Verify switching behavior.

### Phase 5: Energy Automation

- Implement presence monitoring.
- Add an absence timer.
- Define automatic lighting rules.
- Add temperature-based fan control.
- Test different occupancy scenarios.

### Phase 6: AI Integration

- Install Ollama.
- Download the selected local language model.
- Build the natural-language command parser.
- Generate structured JSON commands.
- Validate commands using Pydantic.
- Connect the backend to MQTT.

### Phase 7: Voice Integration

- Implement audio recording.
- Integrate speech-to-text.
- Add wake-word detection.
- Connect recognized commands to the chatbot.
- Add optional text-to-speech responses.

---

## 🛠️ 13. Challenges Encountered and Troubleshooting

Developing an IoT system involves more than connecting components. Several hardware and communication issues must be identified and solved independently.

### MQTT Network Configuration

**Problem:** The MQTT client could not connect to port 1883 using the computer's local IP address.

**Investigation:**
- Checked network connectivity using `ping`.
- Tested TCP connectivity using `Test-NetConnection`.
- Investigated the Mosquitto process.
- Identified the local-only broker configuration.
- Investigated port conflicts caused by an already-running Mosquitto instance.

**Technical lesson:** A broker accepting local connections does not necessarily accept connections from other devices on the network.

### ESP8266 Serial Communication

**Problem:** Serial Monitor output was initially unavailable during testing.

**Investigation:**
- Checked the selected COM port.
- Verified the board configuration.
- Checked the baud rate.
- Uploaded a minimal Serial Monitor test.

**Result:** The ESP8266 successfully displayed test messages, confirming that the board was executing the uploaded sketch and that serial communication was working.

### Relay Switching

**Problem:** The relay did not switch the fan reliably between ON and OFF states.

**Observed behavior:**
- The relay changed state briefly during upload.
- The relay indicator LED changed brightness instead of switching cleanly.
- A faint clicking sound was observed.
- Repeating LOW/HIGH commands did not produce reliable switching.

**Investigation:**
- Checked the ESP8266 D1 connection.
- Checked relay VCC and GND.
- Tested the relay independently of MQTT.
- Examined active-LOW and active-HIGH behavior.
- Investigated possible 3.3 V GPIO and 5 V relay compatibility issues.

**Current status:** Relay switching requires further hardware verification. The relay module's exact model, power requirements, and input compatibility must be confirmed before considering the fan-control circuit operational.

### Debugging Method

A major lesson from this process is to isolate each subsystem.

The recommended debugging order is:

1. Verify ESP8266 execution.
2. Verify Serial Monitor output.
3. Verify GPIO output.
4. Verify relay switching.
5. Verify fan power connections.
6. Verify MQTT communication.
7. Integrate the backend and chatbot.

This avoids confusing hardware failures with software or network failures.

---

## 📚 14. What I Learned

This project provided practical experience with several areas of software engineering, embedded systems, and artificial intelligence.

### IoT and Embedded Systems

- Programming the ESP8266 using Arduino IDE and C++.
- Understanding GPIO pins and digital input/output.
- Connecting sensors and actuators.
- Reading environmental sensor measurements.
- Detecting movement using a PIR sensor.
- Understanding relay modules and electrical switching.
- Separating microcontroller control signals from external device power.

### Networking and Communication

- Understanding Wi-Fi communication between IoT devices.
- Learning the MQTT publish/subscribe architecture.
- Installing and configuring a Mosquitto broker.
- Creating MQTT topics and message structures.
- Testing MQTT using command-line tools.
- Understanding local IP addresses, ports, and network accessibility.
- Diagnosing TCP connection failures.

### Python Backend Development

- Building a backend for an IoT application.
- Integrating MQTT with Python.
- Processing messages between software and hardware.
- Organizing application modules.
- Handling structured data using JSON.

### Artificial Intelligence

- Understanding how large language models can interpret natural-language commands.
- Exploring local LLM execution with Ollama.
- Converting natural-language requests into structured JSON.
- Using validation to prevent invalid hardware commands.
- Exploring speech-to-text and text-to-speech technologies.

### Automation and Energy Management

- Designing event-driven automation.
- Using motion detection to infer occupancy.
- Implementing absence timers.
- Combining environmental measurements with automation rules.
- Understanding the difference between automated switching and actual energy-consumption measurement.

### Problem-Solving and Debugging

- Testing hardware and software components independently.
- Reading Serial Monitor output.
- Diagnosing network connectivity problems.
- Investigating relay input compatibility.
- Using incremental development instead of integrating everything at once.

---

## 📁 15. Proposed Repository Structure

```text
smart-home-iot/
│
├── backend/
│   ├── main.py
│   ├── mqtt_client.py
│   ├── command_executor.py
│   │
│   ├── chatbot/
│   │   ├── parser.py
│   │   └── schemas.py
│   │
│   ├── validation/
│   │   └── validator.py
│   │
│   ├── audio/
│   │   ├── wake_word.py
│   │   ├── stt.py
│   │   ├── tts.py
│   │   └── record.py
│   │
│   └── energy/
│       └── manager.py
│
├── esp8266/
│   └── smart_home.ino
│
│   
│
├── config/
│   └── devices.json
│
│   
│  
│   
│
├── tests/
│   ├── mqtt_test.py
│   └── command_test.py
│
├── .gitignore
└── README.md
```



---

## 🚀 16. Future Improvements

Possible improvements include:

- Complete reliable MQTT-based control of all connected devices.
- Finish relay and fan integration.
- Implement the complete chatbot-to-MQTT pipeline.
- Integrate voice commands and wake-word detection.
- Add a graphical Smart Home dashboard.
- Add actual energy-consumption monitoring.
- Integrate ESP32-CAM with computer vision.
- Implement person detection and more reliable occupancy estimation.
- Add device-state synchronization.
- Add MQTT authentication and access control.
- Store historical sensor measurements.
- Display temperature, humidity, and energy-consumption graphs.
- Support multiple rooms and additional IoT devices.
- Improve automation rules using configurable thresholds and timers.

---

## 🎓 17. Conclusion

This Smart Home project explores the integration of IoT, artificial intelligence, embedded programming, networking, and automation into one practical application.

The system is designed to provide natural-language control of household devices while reducing unnecessary energy consumption through sensor-based automation.

Beyond the final application, the project provides hands-on experience with microcontroller programming, MQTT communication, hardware integration, Python development, AI-based command interpretation, and systematic debugging.

It also establishes a modular foundation that can be extended with additional sensors, actuators, computer vision, and intelligent automation features.

---

## 👩‍💻 Author

Babi Mariam

Software Engineering Student

**Areas explored:**
- Internet of Things (IoT)
- Artificial Intelligence
- Embedded Systems
- Python Development
- MQTT and Networking
- Automation


---

⭐ If you find this project interesting, feel free to explore the repository and its implementation.
