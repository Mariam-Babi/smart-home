from faster_whisper import WhisperModel

MODEL_SIZE = "small"
_model = None


def get_model():
    global _model
    if _model is None:
        print(f"Loading Whisper model '{MODEL_SIZE}'...")
        _model = WhisperModel(MODEL_SIZE, device="cpu", compute_type="int8")
        print("Model loaded.")
    return _model


def transcribe(filename):
    segments, info = get_model().transcribe(
        filename,
        beam_size=5,
        language="en",      # remove or change if you speak another language
        vad_filter=True     # ignore silence
    )
    return " ".join(segment.text.strip() for segment in segments).strip()