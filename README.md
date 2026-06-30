# Voice-Based Concept Understanding Analyser (VBCUA)

VBCUA is a local-first Streamlit internship project that evaluates how well a user explains a concept through spoken audio.

## Features

- Upload audio explanations.
- Transcribe speech with local Whisper-compatible tools.
- Compare the transcript against a reference concept using Sentence-BERT embeddings.
- Analyze fluency with Librosa metrics such as pause ratio, RMS energy, filler-word count, and words per minute.
- Calculate a clear final score and label: Strong, Moderate, or Poor.
- Save results to Supabase when credentials are configured.
- Fall back to `local_results.jsonl` when Supabase is not configured.
- Generate a downloadable PDF report.

## Project Structure

```text
app.py
core/
  transcription.py
  semantic_similarity.py
  audio_features.py
  scoring.py
db/
  supabase_client.py
reports/
  pdf_generator.py
sql/
  schema.sql
requirements.txt
README.md
```

## Local Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

The first transcription and semantic-similarity run may download open-source models. After that, they are cached locally.

## Supabase Setup

1. Create a free Supabase project.
2. Open the SQL editor and run `sql/schema.sql`.
3. Set environment variables:

```bash
set SUPABASE_URL=your-project-url
set SUPABASE_KEY=your-anon-or-service-key
```

If these variables are missing, the app still works and writes demo results to `local_results.jsonl`.

## Scoring

Weights are configured in `core/scoring.py`:

- Semantic similarity: 70%
- Pause control: 15%
- Filler-word control: 10%
- RMS energy: 5%

This keeps the scoring explainable and easy to tune for a mentor demo.

## Notes

- Use short audio samples for faster local demo runs.
- WAV or MP3 files are recommended.
- For completely offline demos, run the app once with internet access so models are cached.
