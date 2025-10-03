import os, sys, json, requests
from tools.download_tool import DownloadTool
from tools.transcribe_tool import TranscribeTool
from tools.summarize_tool import SummarizeTool

#  1. Load metadata from provided URL
url = sys.argv[1] if len(sys.argv) > 1 else None
if not url:
    print(" No metadata URL provided.")
    sys.exit(1)

response = requests.get(url)
response.raise_for_status()
data = response.json()
results = data.get("data", {}).get("results", [])

#  2. Initialize custom tools
download_tool = DownloadTool()
transcribe_tool = TranscribeTool()
summarize_tool = SummarizeTool()

#  3. Process recordings & build metadata
metadata_records = []
for entry in results:
    base = {
        "id": entry.get("id"),
        "user": entry.get("user"),
        "user_id": entry.get("user_id"),
        "phone_number": entry.get("phone_number"),
        "call_length": entry.get("call_length"),
        "call_date": entry.get("call_date"),
        "call_type": entry.get("call_type")
    }

for i, rec in enumerate(entry.get("recording", [])):
    src = rec.get("src")
    rid = rec.get("recording_id")
    filename = f"input/{base['id']}_{i}.mp3"
    transcript_path = f"transcripts/{base['id']}_{i}.mp3.txt"
    summary_path = f"input/{base['id']}_{i}_summary.txt"

    print(f"\n Downloading: {src}")
    download_tool.run(src, filename)

    # 📝 Check if transcript exists
    if os.path.exists(transcript_path):
        print(f" Transcript exists: {transcript_path}")
        with open(transcript_path, "r", encoding="utf-8") as f:
            transcript = f.read()
    else:
        print(f" Transcribing: {filename}")
        transcript = transcribe_tool.run(filename)
        with open(transcript_path, "w", encoding="utf-8") as f:
            f.write(transcript)

    # 🧠 Check if summary exists
    if os.path.exists(summary_path):
        print(f" Summary exists: {summary_path}")
        with open(summary_path, "r", encoding="utf-8") as f:
            summary = f.read()
    else:
        print(f" Summarizing transcript...")
        summary = summarize_tool.run(transcript)
        with open(summary_path, "w", encoding="utf-8") as f:
            f.write(summary)

    # 📦 Compile metadata
    record = base.copy()
    record.update({
        "src": src,
        "recording_id": rid,
        "filename": filename,
        "transcript": transcript,
        "summary": summary,
        "transcript_link": f"/transcripts/{os.path.basename(transcript_path)}",
        "audio_link": f"/input/{os.path.basename(filename)}"
    })

    metadata_records.append(record)

#  4. Save metadata
with open("metadata.json", "w", encoding="utf-8") as f:
    json.dump(metadata_records, f, indent=2)

print("\n All recordings processed. Metadata written to metadata.json.")