from audio.record import record_audio
from audio.stt import transcribe

print("Starting test...")
record_audio()

print("Transcribing...")
text = transcribe("command.wav")

print("\nRecognized text:")
print(text)