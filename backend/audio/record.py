import sounddevice as sd
import scipy.io.wavfile as wav


def record_audio(
    filename="command.wav",
    duration=5,
    sample_rate=16000
):

    print("Listening...")

    audio = sd.rec(
        int(
            duration *
            sample_rate
        ),
        samplerate=sample_rate,
        channels=1,
        dtype="int16"
    )

    sd.wait()

    wav.write(
        filename,
        sample_rate,
        audio
    )

    print("Recording finished.")