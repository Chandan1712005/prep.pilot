from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import whisper
import os
import re
import tempfile

app = FastAPI(
    title="Whisper Transcription Service",
    description="Simple local transcription endpoint using OpenAI Whisper",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

MODEL_NAME = os.environ.get("WHISPER_MODEL", "small.en")
print(f"Loading Whisper model: {MODEL_NAME}")
model = whisper.load_model(MODEL_NAME)
print("Whisper model loaded successfully")

SUPPORTED_EXTENSIONS = {".wav", ".mp3", ".m4a", ".mp4", ".aac", ".ogg", ".webm", ".flac"}


def clean_transcript(text: str) -> str:
    cleaned = re.sub(r"\s+", " ", text).strip()
    cleaned = re.sub(r"\bi\b", "I", cleaned)
    return cleaned


@app.post("/transcribe")
async def transcribe_audio(file: UploadFile = File(...)):
    suffix = os.path.splitext(file.filename)[1].lower() or ".wav"
    if suffix not in SUPPORTED_EXTENSIONS:
        raise HTTPException(status_code=400, detail=f"Unsupported audio format: {suffix}")

    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(await file.read())
        tmp.flush()
        audio_path = tmp.name

    try:
        result = model.transcribe(
            audio_path,
            language="en",
            task="transcribe",
            temperature=0.0,
            best_of=3,
            fp16=False,
            verbose=False,
        )
        transcript_text = clean_transcript(result.get("text", "").strip())
        return {
            "text": transcript_text,
            "language": result.get("language", "en"),
            "segments": result.get("segments", []),
            "raw": result,
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
    finally:
        try:
            os.remove(audio_path)
        except OSError:
            pass


if __name__ == "__main__":
    import uvicorn

    port = int(os.environ.get("WHISPER_PORT", "8000"))
    uvicorn.run("whisper_service:app", host="0.0.0.0", port=port)
