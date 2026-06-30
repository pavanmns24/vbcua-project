from __future__ import annotations

import tempfile
from pathlib import Path

import pandas as pd
import streamlit as st

from core.audio_features import analyze_audio
from core.scoring import score_understanding
from core.semantic_similarity import compare_with_reference
from core.transcription import transcribe_audio
from db.supabase_client import save_evaluation
from reports.pdf_generator import build_pdf_report


DEMO_TOPICS = {
    "Photosynthesis": (
        "Photosynthesis is the process by which green plants use sunlight, carbon dioxide, "
        "and water to produce glucose and oxygen. Chlorophyll captures light energy, and the "
        "process mainly occurs in chloroplasts."
    ),
    "Machine Learning": (
        "Machine learning is a field of artificial intelligence where computer systems learn "
        "patterns from data and improve performance on tasks without being explicitly programmed "
        "for every rule."
    ),
    "Database Normalization": (
        "Database normalization organizes data into related tables to reduce redundancy, improve "
        "data integrity, and make updates more consistent through normal forms and relationships."
    ),
}


def save_upload(uploaded_file) -> Path:
    suffix = Path(uploaded_file.name).suffix or ".wav"
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp_file:
        temp_file.write(uploaded_file.getbuffer())
        return Path(temp_file.name)


def draw_waveform(samples, sample_rate: int) -> None:
    if samples.size == 0:
        st.info("Waveform preview is unavailable for this audio file.")
        return

    max_points = 4000
    step = max(1, len(samples) // max_points)
    reduced = samples[::step]
    times = [i * step / sample_rate for i in range(len(reduced))]
    st.line_chart(pd.DataFrame({"time": times, "amplitude": reduced}).set_index("time"))


def main() -> None:
    st.set_page_config(page_title="VBCUA", page_icon="V", layout="wide")
    st.title("Voice-Based Concept Understanding Analyser")
    st.caption("Local-first speech transcription, semantic scoring, fluency analysis, and PDF reporting.")

    with st.sidebar:
        st.header("Reference Concept")
        selected = st.selectbox("Choose a demo topic", ["Custom"] + list(DEMO_TOPICS.keys()))
        if selected == "Custom":
            topic = st.text_input("Topic name", placeholder="Example: Newton's Laws")
            reference_text = st.text_area(
                "Reference explanation",
                height=180,
                placeholder="Paste the ideal concept explanation here.",
            )
        else:
            topic = selected
            reference_text = st.text_area("Reference explanation", DEMO_TOPICS[selected], height=180)

        user_name = st.text_input("User name", value="Demo User")

    uploaded_audio = st.file_uploader(
        "Upload an audio explanation",
        type=["wav", "mp3", "m4a", "ogg", "flac"],
        help="For best local processing, WAV or MP3 files work well.",
    )

    if uploaded_audio:
        st.audio(uploaded_audio)

    analyze = st.button("Analyze Understanding", type="primary")

    if not analyze:
        st.info("Add a reference concept and upload audio to start the analysis.")
        return

    if not reference_text.strip():
        st.error("Please enter a reference concept explanation.")
        return
    if not uploaded_audio:
        st.error("Please upload an audio file.")
        return

    audio_path = save_upload(uploaded_audio)

    try:
        with st.status("Analyzing audio...", expanded=True) as status:
            st.write("Transcribing speech locally.")
            transcript_result = transcribe_audio(audio_path)

            st.write("Computing semantic similarity.")
            similarity_result = compare_with_reference(reference_text, transcript_result.text)

            st.write("Extracting fluency and audio features.")
            audio_result = analyze_audio(audio_path, transcript_result.text)

            st.write("Calculating final score.")
            score_result = score_understanding(
                semantic_score=similarity_result.similarity,
                pause_ratio=audio_result.pause_ratio,
                filler_rate=audio_result.filler_rate,
                rms_energy=audio_result.rms_energy,
            )

            report_payload = {
                "user_name": user_name,
                "topic": topic or "Custom Concept",
                "reference_text": reference_text,
                "transcript": transcript_result.text,
                "transcription_engine": transcript_result.engine,
                "semantic_similarity": similarity_result.similarity,
                "semantic_feedback": similarity_result.feedback,
                "audio_features": audio_result.as_dict(),
                "score": score_result.final_score,
                "label": score_result.label,
                "feedback": score_result.feedback,
            }

            st.write("Saving result to Supabase or local fallback.")
            save_info = save_evaluation(report_payload)
            report_payload["save_status"] = save_info

            st.write("Generating PDF report.")
            pdf_bytes = build_pdf_report(report_payload)
            status.update(label="Analysis complete", state="complete")

        left, right = st.columns([2, 1])
        with left:
            st.subheader("Transcript")
            st.write(transcript_result.text or "No speech was transcribed.")

            st.subheader("Waveform")
            draw_waveform(audio_result.samples, audio_result.sample_rate)

        with right:
            st.metric("Understanding Score", f"{score_result.final_score:.1f}/100", score_result.label)
            st.metric("Semantic Similarity", f"{similarity_result.similarity:.2f}")
            st.metric("Pause Ratio", f"{audio_result.pause_ratio:.2f}")
            st.metric("Filler Words", str(audio_result.filler_count))

        st.subheader("Feedback")
        st.write(score_result.feedback)
        st.write(similarity_result.feedback)

        st.subheader("Metrics")
        st.dataframe(pd.DataFrame([audio_result.as_dict()]), use_container_width=True)

        if save_info.get("saved"):
            st.success("Result saved to Supabase.")
        else:
            st.warning(f"Supabase save skipped. Local fallback: {save_info.get('message')}")

        st.download_button(
            "Download PDF Report",
            data=pdf_bytes,
            file_name="vbcua_report.pdf",
            mime="application/pdf",
        )
    except Exception as exc:
        st.error(f"Analysis failed: {exc}")
        st.exception(exc)
    finally:
        audio_path.unlink(missing_ok=True)


if __name__ == "__main__":
    main()

