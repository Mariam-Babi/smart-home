from chatbot.parser import parse_command


tests = [
    "Turn off the living room light",
    "Turn on the fan",
    "Is the temperature high?",
    "Switch on the bedroom light"
]


for text in tests:

    print("\nUSER:", text)

    command = parse_command(text)

    print("COMMAND:", command)