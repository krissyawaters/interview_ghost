# ui/overlay.py

from PySide6 import QtWidgets, QtCore, QtGui


class OverlayWindow(QtWidgets.QWidget):
    """Small always-on-top window to show the latest question and answer."""

    # emitted when user hits "Generate answer"
    request_answer = QtCore.Signal(str)
    # start/stop recording
    request_record_start = QtCore.Signal()
    request_record_stop = QtCore.Signal()

    def __init__(self):
        super().__init__()

        self.setWindowTitle("Interview Ghost")
        self.setWindowFlag(QtCore.Qt.WindowStaysOnTopHint, True)
        self.setWindowFlag(QtCore.Qt.Tool, True)  # smaller taskbar footprint

        self._recording = False

        self._build_ui()
        self._setup_shortcuts()

    def _build_ui(self):
        layout = QtWidgets.QVBoxLayout()

        # Question input
        self.question_edit = QtWidgets.QTextEdit()
        self.question_edit.setPlaceholderText("Paste or type the interview question here...")
        self.question_edit.setFixedHeight(80)

        # Role context input (optional)
        self.role_edit = QtWidgets.QTextEdit()
        self.role_edit.setPlaceholderText("Optional: paste key lines from the job description here.")
        self.role_edit.setFixedHeight(60)

        # Buttons
        button_layout = QtWidgets.QHBoxLayout()

        self.record_btn = QtWidgets.QPushButton("Start recording")
        self.generate_btn = QtWidgets.QPushButton("Generate answer")
        self.clear_btn = QtWidgets.QPushButton("Clear")

        button_layout.addWidget(self.record_btn)
        button_layout.addWidget(self.generate_btn)
        button_layout.addWidget(self.clear_btn)

        # Answer display
        self.answer_view = QtWidgets.QTextEdit()
        self.answer_view.setReadOnly(True)
        self.answer_view.setPlaceholderText("Suggested answer will appear here.")

        # Add widgets
        layout.addWidget(QtWidgets.QLabel("Question"))
        layout.addWidget(self.question_edit)
        layout.addWidget(QtWidgets.QLabel("Role context (optional)"))
        layout.addWidget(self.role_edit)
        layout.addLayout(button_layout)
        layout.addWidget(QtWidgets.QLabel("Suggested answer"))
        layout.addWidget(self.answer_view)

        self.setLayout(layout)
        self.resize(500, 400)

        # Wire events
        self.record_btn.clicked.connect(self._on_record_clicked)
        self.generate_btn.clicked.connect(self._on_generate_clicked)
        self.clear_btn.clicked.connect(self._on_clear_clicked)

    def _on_record_clicked(self):
        # toggle behavior: start or stop
        if not self._recording:
            self._recording = True
            self.record_btn.setText("Stop + transcribe")
            self.request_record_start.emit()
            self.set_answer_text("Listening...")
        else:
            self._recording = False
            self.record_btn.setText("Start recording")
            self.request_record_stop.emit()

    def _on_generate_clicked(self):
        question = self.question_edit.toPlainText()
        self.request_answer.emit(question)

    def _on_clear_clicked(self):
        self.question_edit.clear()
        self.answer_view.clear()

    def _setup_shortcuts(self):
        # Enter to generate, Ctrl+L to clear
        generate_shortcut = QtGui.QShortcut(QtGui.QKeySequence("Return"), self)
        generate_shortcut.activated.connect(self._on_generate_clicked)

        clear_shortcut = QtGui.QShortcut(QtGui.QKeySequence("Ctrl+L"), self)
        clear_shortcut.activated.connect(self._on_clear_clicked)

    def set_answer_text(self, text: str):
        self.answer_view.setPlainText(text)

    def get_role_context(self) -> str:
        return self.role_edit.toPlainText()

    def set_question_text(self, text: str):
        """Fill the question box (used after audio transcription)."""
        self.question_edit.setPlainText(text)
