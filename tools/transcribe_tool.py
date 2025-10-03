import os
import whisper

class TranscribeTool:
    def __init__(self):
        self.model = whisper.load_model("base")

    def run(self, filepath):
        transcript_path = f"transcripts/{os.path.basename(filepath)}.txt"
        if os.path.exists(transcript_path):
            with open(transcript_path, "r", encoding="utf-8") as f:
                return f.read()
        result = self.model.transcribe(filepath)
        transcript = result["text"]
        with open(transcript_path, "w", encoding="utf-8") as f:
            f.write(transcript)
        return transcript