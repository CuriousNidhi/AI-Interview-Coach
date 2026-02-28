import streamlit as st
import time
import cv2
import numpy as np
from realtime_engine import start_realtime_analysis, stop_realtime_analysis, get_live_metrics, get_current_score
from llm_feedback import request_feedback
from pdf_report_clean import generate_pdf_report
from config import DEFAULT_ANALYSIS_DURATION_SECONDS
import threading
import base64

st.set_page_config(page_title="AI Smart Interview Coach", layout="wide")


def main():
    st.title("AI Smart Interview Coach")

    with st.sidebar:
        duration = st.number_input("Analysis duration (seconds)", min_value=10, max_value=600, value=DEFAULT_ANALYSIS_DURATION_SECONDS)
        mode = st.selectbox("Mode", ["Basic", "Advanced"])
import streamlit as st
import time
import cv2
import numpy as np
from realtime_engine import start_realtime_analysis, stop_realtime_analysis, get_live_metrics, get_current_score
from llm_feedback import request_feedback
from pdf_report_clean import generate_pdf_report
from config import DEFAULT_ANALYSIS_DURATION_SECONDS
import threading

st.set_page_config(page_title="AI Smart Interview Coach", layout="wide")


def main():
    st.title("AI Smart Interview Coach")

    with st.sidebar:
        duration = st.number_input("Analysis duration (seconds)", min_value=10, max_value=600, value=DEFAULT_ANALYSIS_DURATION_SECONDS)
        mode = st.selectbox("Mode", ["Basic", "Advanced"])

    col1, col2 = st.columns([2, 1])

    # Controls
    control_col = col2
    if "running" not in st.session_state:
        st.session_state.running = False
    if "transcript" not in st.session_state:
        st.session_state.transcript = ""

    if control_col.button("Start Live Interview") and not st.session_state.running:
        start_realtime_analysis()
        st.session_state.running = True

    if control_col.button("Stop") and st.session_state.running:
        stop_realtime_analysis()
        st.session_state.running = False

    # Live video display (independent of engine)
    img_placeholder = col1.image(np.zeros((480, 640, 3), dtype=np.uint8), channels="BGR")

    score_placeholder = col2.metric("Confidence Score", "0.0")
    level_placeholder = col2.text("Level: N/A")

    chart = st.line_chart([], height=200)

    progress_bar = st.progress(0)

    # live metrics area
    metrics_area = st.empty()

    def update_loop():
        start_time = time.time()
        scores = []
        cap = cv2.VideoCapture(0)
        try:
            while st.session_state.running and (time.time() - start_time) < duration:
                    # read a frame
                    ret, frame = cap.read()
                    if not ret or frame is None:
                        # show an inline diagnostic message once
                        metrics_area.markdown(
                            "**Camera warning:** couldn't read frame from the camera. "
                            "Ensure the camera isn't used by another app and that the correct device index is selected."
                        )
                        # try a brief backoff then continue; this keeps the UI responsive
                        time.sleep(0.5)
                        continue
                    img_placeholder.image(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))

                metrics = get_live_metrics()
                cur = get_current_score()
                score = cur.get("final_confidence_score", 0.0)
                scores.append(score)
                score_placeholder.metric("Confidence Score", f"{score:.2f}")
                level_placeholder.write(f"Level: {cur.get('level', 'N/A')}")

                # update chart
                chart.add_rows([{"score": score}])

                # update progress
                elapsed = int(time.time() - start_time)
                progress = min(1.0, elapsed / max(1, duration))
                progress_bar.progress(int(progress * 100))

                # metrics display
                metrics_area.markdown(
                    f"**Emotion:** {metrics.get('emotion_label', 'N/A')}  \\"
                    f"**Eye contact:** {metrics.get('eye_contact_score', 0.0):.2f}  \\" "
                    f"**Filler count:** {metrics.get('filler_count',0)}  \\ "
                    f"**Speech energy:** {metrics.get('energy', 0.0):.3f}"
                )

                time.sleep(1)

        finally:
            cap.release()

    # run update loop in background thread to keep UI responsive
    if 'updater' not in st.session_state:
        st.session_state.updater = None

    if st.session_state.running and (st.session_state.updater is None or not st.session_state.updater.is_alive()):
        st.session_state.updater = threading.Thread(target=update_loop, daemon=True)
        st.session_state.updater.start()

    # After session finishes
    if not st.session_state.running and st.session_state.updater is not None:
        # Give the background threads a moment to finish
        time.sleep(0.5)
        metrics = get_live_metrics()
        transcript = metrics.get('transcript', '')
        st.session_state.transcript = transcript

        st.header("Session Summary")
        st.write(metrics)

        # request AI feedback
        with st.spinner("Generating AI feedback..."):
            payload = {
                "transcript": transcript,
                "scores": {"final_confidence_score": metrics.get('final_confidence_score')},
                "emotion": metrics.get('emotion_label'),
                "confidence": metrics.get('final_confidence_score')
            }
            ai_feedback = request_feedback(payload)
        st.subheader("AI Feedback")
        st.json(ai_feedback)

        # improved answer
        improved = ai_feedback.get('improved_answer', '') if isinstance(ai_feedback, dict) else ''
        st.subheader("Improved Answer")
        st.write(improved)

        # PDF download
        pdf_bytes = generate_pdf_report({"candidate_name": "Candidate", "transcript": transcript, "llm_feedback": ai_feedback or {}}, filename="interview_report.pdf")
        if pdf_bytes:
            st.download_button("Download PDF Report", data=pdf_bytes, file_name="interview_report.pdf", mime="application/pdf")


if __name__ == '__main__':
    main()
    speech_error_message: str | None = None

    # Step 1: Face analysis
    try:
        face_analyzer = FaceAnalyzer()
        emotion, emotion_score, eye_contact_score = face_analyzer.analyze_face(
            show_video=show_video,
            duration=analysis_duration,
        )
        face_results = {
            "emotion": emotion,
            "emotion_score": emotion_score,
            "eye_contact_score": eye_contact_score,
        }
    except Exception:
        logger.exception("Face analysis failed")
        face_results = {
            "emotion": "neutral",
            "emotion_score": 0,
            "eye_contact_score": 0,
        }
        face_error_message = (
            "Face analysis is unavailable on this environment (webcam/MediaPipe/TensorFlow not accessible). "
            "Using neutral defaults so you can still review feedback."
        )

    # Step 2: Speech analysis
    speech_analyzer = SpeechAnalyzer()
    try:
        speech_results = speech_analyzer.run_analysis(
            duration=speech_duration,
            audio_file=PATHS["audio_output"],
        )
    except Exception as e:
        logger.exception("Speech analysis failed")
        speech_results = {
            "transcript": "",
            "filler_count": 0,
            "speech_emotion_score": 0,
            "clarity_score": 0,
            "speech_emotion": "neutral",
            "audio_features": {"pitch": 0, "energy": 0, "tempo": 0},
            "detected_fillers": [],
        }
        speech_error_message = (
            "Speech analysis is unavailable on this environment (microphone not accessible). "
            "Using neutral defaults so you can still review feedback."
        )

    # Step 3: Confidence scoring
    scorer = ConfidenceScorer()
    conf = scorer.calculate_confidence(
        emotion_score=face_results["emotion_score"],
        eye_contact_score=face_results["eye_contact_score"],
        filler_count=speech_results["filler_count"],
        speech_emotion_score=speech_results["speech_emotion_score"],
        clarity_score=speech_results["clarity_score"],
    )
    suggestions = scorer.get_suggestions(
        emotion=face_results["emotion"],
        emotion_score=face_results["emotion_score"],
        eye_contact_score=face_results["eye_contact_score"],
        filler_count=speech_results["filler_count"],
        speech_emotion=speech_results["speech_emotion"],
        speech_emotion_score=speech_results["speech_emotion_score"],
        clarity_score=speech_results["clarity_score"],
    )

    return {
        "face_results": face_results,
        "speech_results": speech_results,
        "confidence_results": conf,
        "suggestions": suggestions,
        "face_error_message": face_error_message,
        "speech_error_message": speech_error_message,
    }


# Main content (Streamlit UI)
if not st.session_state.analysis_complete:
    st.info("Click **Start Interview Analysis** below to begin.")
    if st.button("Start Interview Analysis", type="primary", use_container_width=True):
        progress_bar = st.progress(0)
        status = st.empty()

        status.text("Running analysis pipeline...")
        progress_bar.progress(25)

        results = run_full_analysis(
            analysis_duration=analysis_duration,
            speech_duration=speech_duration,
            show_video=toggle_camera,
        )

        st.session_state.face_results = results["face_results"]
        st.session_state.speech_results = results["speech_results"]
        st.session_state.confidence_results = results["confidence_results"]
        st.session_state.suggestions = results["suggestions"]
        st.session_state.face_error_message = results.get("face_error_message")
        st.session_state.speech_error_message = results.get("speech_error_message")

        # LLM feedback layer (does not affect core scoring)
        face_results = st.session_state.face_results
        speech_results = st.session_state.speech_results
        conf = st.session_state.confidence_results

        progress_bar.progress(75)
        status.text("Generating AI coach feedback...")

        llm_payload = {
            "transcript": speech_results.get("transcript", ""),
            "emotion": face_results.get("emotion", ""),
            "eye_contact_score": face_results.get("eye_contact_score", 0),
            "filler_count": speech_results.get("filler_count", 0),
            "clarity_score": speech_results.get("clarity_score", 0),
            "confidence_score": conf.get("score", 0),
        }
        with st.spinner("Generating AI interview coach feedback..."):
            st.session_state.llm_feedback = generate_llm_feedback(llm_payload)

        progress_bar.progress(100)
        status.text("Analysis complete.")
        st.session_state.analysis_complete = True
        time.sleep(0.5)
        st.rerun()

else:
    # Results view
    st.success("Analysis complete. Review your results below.")
    face_results = st.session_state.face_results
    speech_results = st.session_state.speech_results
    conf = st.session_state.confidence_results
    suggestions = st.session_state.suggestions or []

    # Candidate name for reporting
    default_name = st.session_state.get("candidate_name", "")
    candidate_name = st.text_input("Candidate name (for report)", value=default_name)
    st.session_state.candidate_name = candidate_name

    if st.session_state.face_error_message:
        st.warning(st.session_state.face_error_message)
    if st.session_state.speech_error_message:
        st.warning(st.session_state.speech_error_message)

    # Confidence score + level
    score = conf["score"]
    level = conf["level"]
    st.markdown("---")
    st.header("Confidence Score")
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.metric("Score", f"{score:.1f} / 100")
        if level == "High":
            st.success(f"Performance level: **{level}**")
        elif level == "Medium":
            st.info(f"Performance level: **{level}**")
        else:
            st.warning(f"Performance level: **{level}**")
    st.info(conf["feedback"])

    # Transcript
    st.markdown("---")
    st.header("Transcript")
    st.text_area("Speech transcript", value=speech_results.get("transcript", "") or "(No speech detected)", height=120, disabled=True)

    # Breakdown chart
    st.markdown("---")
    st.header("Score Breakdown")
    breakdown = conf["breakdown"]
    df_breakdown = pd.DataFrame({
        "Factor": [
            "Facial emotion",
            "Eye contact",
            "Filler words",
            "Speech emotion",
            "Clarity",
        ],
        "Points": [
            breakdown["emotion_score"],
            breakdown["eye_contact_score"],
            breakdown["filler_word_score"],
            breakdown["speech_emotion_score"],
            breakdown["clarity_score"],
        ],
    })
    st.bar_chart(df_breakdown.set_index("Factor"))
    st.dataframe(df_breakdown, use_container_width=True, hide_index=True)

    # Metrics row
    st.markdown("---")
    st.subheader("Details")
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.metric("Emotion", face_results["emotion"].title())
        st.caption(f"Score: {face_results['emotion_score']}")
    with c2:
        st.metric("Eye contact score", face_results["eye_contact_score"])
    with c3:
        st.metric("Filler words", speech_results["filler_count"])
        if speech_results.get("detected_fillers"):
            st.caption(", ".join(speech_results["detected_fillers"][:5]))
    with c4:
        st.metric("Speech emotion", speech_results.get("speech_emotion", "—").title())
        st.caption(f"Score: {speech_results.get('speech_emotion_score', 0)}")
    if speech_results.get("audio_features"):
        with st.expander("Audio features (pitch, energy, tempo)"):
            st.json(speech_results["audio_features"])

    # Suggestions
    st.markdown("---")
    st.header("Improvement Suggestions")
    for s in suggestions:
        st.markdown(f"- {s}")

    # LLM feedback section
    st.markdown("---")
    st.header("🤖 AI Interview Coach Feedback")
    llm_fb = st.session_state.llm_feedback
    if not llm_fb:
        st.info("LLM feedback unavailable.")
    else:
        st.subheader("Behavioral Analysis")
        st.write(llm_fb.get("behavioral_analysis", ""))

        st.subheader("Communication Feedback")
        st.write(llm_fb.get("communication_feedback", ""))

        st.subheader("Tone Analysis")
        st.write(llm_fb.get("tone_analysis", ""))

        st.subheader("STAR Suggestion")
        st.write(llm_fb.get("star_suggestion", ""))

        st.subheader("Improved Answer")
        st.code(llm_fb.get("improved_answer", ""), language="markdown")

        # Extra motivational note for low confidence
        if score < 50:
            st.info(
                "Your current confidence score is below 50. That's completely fine—"
                "focus on one specific improvement per practice session and re-run "
                "the coach after you practice."
            )

    # PDF report download
    st.markdown("---")
    st.subheader("Download Interview Report")
    try:
        report_data = {
            "candidate_name": st.session_state.get("candidate_name", "") or "Candidate",
            "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "confidence_score": score,
            "level": level,
            "emotion": face_results.get("emotion", ""),
            "eye_contact_score": face_results.get("eye_contact_score", 0),
            "filler_count": speech_results.get("filler_count", 0),
            "clarity_score": speech_results.get("clarity_score", 0),
            "speech_emotion_score": speech_results.get("speech_emotion_score", 0),
            "transcript": speech_results.get("transcript", ""),
            "llm_feedback": st.session_state.llm_feedback or {},
        }
        pdf_bytes = generate_pdf_report(report_data, filename="Interview_Report.pdf")
        st.download_button(
            label="📄 Download Interview Report",
            data=pdf_bytes,
            file_name="Interview_Report.pdf",
            mime="application/pdf",
        )
    except Exception:
        logger.exception("PDF report generation failed")
        st.error("Could not generate PDF report at this time. Please try again later.")

    # Run Again
    st.markdown("---")
    if st.button("Run Again", type="primary", use_container_width=True):
        st.session_state.analysis_complete = False
        st.session_state.face_results = None
        st.session_state.speech_results = None
        st.session_state.confidence_results = None
        st.session_state.suggestions = None
        st.session_state.llm_feedback = None
        st.session_state.face_error_message = None
        st.session_state.speech_error_message = None
        if os.path.exists(PATHS["audio_output"]):
            try:
                os.remove(PATHS["audio_output"])
            except OSError:
                pass
        st.rerun()

# Footer
st.markdown("---")
st.caption("AI Smart Interview Coach | Face + Speech + Confidence Scoring")
