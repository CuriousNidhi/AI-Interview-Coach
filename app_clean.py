import streamlit as st
import time
import cv2
import numpy as np
from realtime_engine import start_realtime_analysis, stop_realtime_analysis, get_live_metrics, get_current_score
from llm_feedback import request_feedback
from pdf_report_clean import generate_pdf_report
from config import DEFAULT_ANALYSIS_DURATION_SECONDS
import threading

st.set_page_config(page_title="AI Smart Interview Coach (Clean)", layout="wide")


def main():
    st.title("AI Smart Interview Coach (Clean)")

    with st.sidebar:
        duration = st.number_input("Analysis duration (seconds)", min_value=10, max_value=600, value=DEFAULT_ANALYSIS_DURATION_SECONDS)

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

    # Live video display
    img_placeholder = col1.image(np.zeros((480, 640, 3), dtype=np.uint8), channels="BGR")

    score_placeholder = col2.metric("Confidence Score", "0.0")

    chart = st.line_chart([], height=200)

    progress_bar = st.progress(0)

    metrics_area = st.empty()

    def update_loop():
        start_time = time.time()
        cap = cv2.VideoCapture(0)
        try:
            while st.session_state.running and (time.time() - start_time) < duration:
                ret, frame = cap.read()
                if ret:
                    img_placeholder.image(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))

                metrics = get_live_metrics()
                cur = get_current_score()
                score = cur.get("final_confidence_score", 0.0)
                score_placeholder.metric("Confidence Score", f"{score:.2f}")

                chart.add_rows([{"score": score}])

                elapsed = int(time.time() - start_time)
                progress = min(1.0, elapsed / max(1, duration))
                progress_bar.progress(int(progress * 100))

                metrics_area.markdown(
                    f"**Emotion:** {metrics.get('emotion_label', 'N/A')}  "
                    f"**Eye contact:** {metrics.get('eye_contact_score', 0.0):.2f}  "
                    f"**Filler count:** {metrics.get('filler_count',0)}  "
                    f"**Speech energy:** {metrics.get('energy', 0.0):.3f}"
                )

                time.sleep(1)

        finally:
            cap.release()

    if 'updater' not in st.session_state:
        st.session_state.updater = None

    if st.session_state.running and (st.session_state.updater is None or not st.session_state.updater.is_alive()):
        st.session_state.updater = threading.Thread(target=update_loop, daemon=True)
        st.session_state.updater.start()

    if not st.session_state.running and st.session_state.updater is not None:
        time.sleep(0.5)
        metrics = get_live_metrics()
        transcript = metrics.get('transcript', '')
        st.session_state.transcript = transcript

        st.header("Session Summary")
        st.write(metrics)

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

        improved = ai_feedback.get('improved_answer', '') if isinstance(ai_feedback, dict) else ''
        st.subheader("Improved Answer")
        st.write(improved)

        pdf_bytes = generate_pdf_report({"candidate_name": "Candidate", "transcript": transcript, "llm_feedback": ai_feedback or {}}, filename="interview_report.pdf")
        if pdf_bytes:
            st.download_button("Download PDF Report", data=pdf_bytes, file_name="interview_report.pdf", mime="application/pdf")


if __name__ == '__main__':
    main()
