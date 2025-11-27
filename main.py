# main.py

import sys
from pathlib import Path

from PySide6 import QtWidgets, QtCore

from core.ai_brain import ProfileManager, AIBrain
from core.audio_tools import StreamingRecorder, transcribe_wav
from ui.overlay import OverlayWindow

class TranscriptionWorker(QtCore.QThread):
    finished_with_result = QtCore.Signal(str, str)  # (question_text, answer_text)
    error = QtCore.Signal(str)

    def __init__(self, wav_path: Path, role_context: str, brain: AIBrain):
        super().__init__()
        self.wav_path = wav_path
        self.role_context = role_context
        self.brain = brain

    def run(self):
        try:
            # 1) Transcribe
            from core.audio_tools import transcribe_wav  # local import to avoid cycles
            text = transcribe_wav(self.wav_path)
            print("DEBUG (worker): Transcribed:", repr(text))

            if not text or not any(c.isalpha() for c in text):
                self.error.emit(
                    f"Transcription was unclear ({text!r}). Try again and speak closer to the mic."
                )
                return

            # 2) Ask the brain
            answer = self.brain.suggest_answer(text, self.role_context)
            self.finished_with_result.emit(text, answer)
        except Exception as e:
            self.error.emit(f"Audio/AI error: {e}")

class AppController(QtCore.QObject):
    def __init__(self, app: QtWidgets.QApplication):
        super().__init__()
        self.app = app

        # Load profiles
        config_path = Path(__file__).parent / "config" / "profiles.json"
        self.profile_manager = ProfileManager(config_path)
        profile = self.profile_manager.get_profile("default")
        self.brain = AIBrain(profile)

        # Audio recorder
        self.recorder = StreamingRecorder()

        # UI
        self.window = OverlayWindow()
        # Connect signals from the overlay to our handlers
        self.window.request_answer.connect(self.handle_request_answer)
        self.window.request_record_start.connect(self.handle_record_start)
        self.window.request_record_stop.connect(self.handle_record_stop)
        self.window.show()

    @QtCore.Slot(str)
    def handle_request_answer(self, question: str):
        """Called whenever the user clicks 'Generate answer'."""
        print("DEBUG: Received question:", question)

        role_context = self.window.get_role_context()
        self.window.set_answer_text("Thinking...")

        try:
            answer = self.brain.suggest_answer(question, role_context)
        except Exception as e:
            answer = f"Error generating answer: {e}"

        self.window.set_answer_text(answer)

    @QtCore.Slot()
    def handle_record_start(self):
        """Start streaming recording."""
        print("DEBUG: Record START requested")
        try:
            self.recorder.start()
            # UI text already set to "Listening..." by the window
        except Exception as e:
            self.window.set_answer_text(f"Audio error starting record: {e}")

    @QtCore.Slot()
    def handle_record_stop(self):
        """Stop recording, transcribe, and generate an answer."""
        print("DEBUG: Record STOP requested")

        try:
            project_dir = Path(__file__).parent
            recordings_dir = project_dir / "recordings"

            # 1) Stop and save audio
            wav_path = self.recorder.stop_and_save(recordings_dir)

            # 2) Transcribe
            text = transcribe_wav(wav_path)
            print("DEBUG: Transcribed:", repr(text))

            if not text:
                self.window.set_answer_text("I didn't catch anything. Try again.")
                return

            # Basic sanity check: require at least one letter
            if not any(c.isalpha() for c in text):
                self.window.set_answer_text(
                    f"Transcription was unclear ({text!r}). "
                    "Try again and speak closer to the mic."
                )
                return

            # 3) Fill the question box with the transcribed text
            self.window.set_question_text(text)

            # 4) Generate an answer from that text
            self.window.set_answer_text("Thinking...")
            role_context = self.window.get_role_context()
            answer = self.brain.suggest_answer(text, role_context)
            self.window.set_answer_text(answer)

        except Exception as e:
            self.window.set_answer_text(f"Audio error during stop: {e}")
            
    @QtCore.Slot(str, str)
    def _on_worker_finished(self, question_text: str, answer_text: str):
        # Update both the question box and answer box from the worker result
        self.window.set_question_text(question_text)
        self.window.set_answer_text(answer_text)
        self._worker = None

    @QtCore.Slot(str)
    def _on_worker_error(self, msg: str):
        self.window.set_answer_text(msg)
        self._worker = None

if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    controller = AppController(app)
    sys.exit(app.exec())
