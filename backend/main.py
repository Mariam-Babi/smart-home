import os
import tempfile

from audio.record import record_audio
from audio.stt import transcribe, get_model
from chatbot.parser import parse_command
from chatbot.schemas import DeviceCommand
from command_executor import execute
from mqtt_client import connect
from home_state import state, start as start_state
import automation


RECORD_SECONDS = 5
WAV_PATH = os.path.join(tempfile.gettempdir(), "smart_home_command.wav")


def print_status():
    print("\n--- HOME STATUS ---")
    print("Temperature:", state["temperature"], "C")
    print("Humidity   :", state["humidity"], "%")
    print("Presence   :", "motion" if state["presence"] else "none")
    print("Devices    :", state["devices"])
    print("Auto mode  :", "ON" if automation.is_enabled() else "OFF")


def handle_text(user_text: str):
    raw_command = parse_command(user_text)
    print("Structured command:", raw_command)

    command = DeviceCommand(**raw_command)
    result = execute(command)

    print("Assistant:", result["message"])


def main():
    print("=" * 50)
    print("SMART HOME VOICE ASSISTANT")
    print("=" * 50)

    get_model()          # load Whisper now so the first command isn't slow

    start_state()        # subscribe to sensor + device topics
    automation.start()   # start the rules engine
    connect()            # connect to MQTT

    print("\nPress ENTER and speak your command.")
    print("Or type a command as text.")
    print("Type 'status' to see sensors, 'exit' to quit.")

    while True:
        try:
            typed = input("\n[ENTER = speak] > ").strip()

            if typed.lower() in ("exit", "quit"):
                break

            if typed.lower() == "status":
                print_status()
                continue

            if typed:
                user_text = typed
            else:
                record_audio(
                    filename=WAV_PATH,
                    duration=RECORD_SECONDS
                )
                user_text = transcribe(WAV_PATH)

                if not user_text:
                    print("Assistant: I didn't hear anything, try again.")
                    continue

                print("You said:", user_text)

            handle_text(user_text)

        except KeyboardInterrupt:
            break

        except Exception as e:
            print("Assistant: I could not process that command.")
            print("DEBUG:", e)

    print("Bye!")


if __name__ == "__main__":
    main()

