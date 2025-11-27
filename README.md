# Interview Ghost 👻

An AI-powered interview assistant that helps you practice and prepare for job interviews with real-time audio transcription and intelligent answer suggestions.

## Features

- **Voice Recording**: Record interview questions with one-click audio capture
- **Real-time Transcription**: Automatic speech-to-text using OpenAI Whisper
- **AI Answer Generation**: Get personalized interview responses using Azure OpenAI
- **Always-on-top Overlay**: Compact window that stays visible during video calls
- **Customizable Profiles**: Tailor responses to your background and experience
- **Keyboard Shortcuts**: Quick access with Enter (generate) and Ctrl+L (clear)

## Quick Start

1. **Install Dependencies**
   ```bash
   pip install PySide6 sounddevice whisper-openai soundfile httpx numpy
   ```

2. **Configure Azure OpenAI**
   - Update your credentials in `core/ai_brain.py`:
     ```python
     AZURE_OPENAI_ENDPOINT = "your-endpoint"
     AZURE_OPENAI_KEY = "your-key"
     AZURE_OPENAI_DEPLOYMENT = "your-deployment-name"
     ```

3. **Run the Application**
   ```bash
   python main.py
   ```

## How to Use

1. **Type or Record**: Enter interview questions manually or use voice recording
2. **Add Context**: Optionally paste job description details for tailored responses
3. **Generate Answer**: Click "Generate answer" or press Enter for AI suggestions
4. **Practice**: Use the suggested responses as a foundation for your own answers

## Project Structure

```
interview_ghost/
├── main.py              # Application entry point and controller
├── config/
│   └── profiles.json    # User profiles and experience data
├── core/
│   ├── ai_brain.py      # Azure OpenAI integration
│   ├── audio_tools.py   # Recording and transcription
│   └── profiles.py      # Profile management
├── ui/
│   └── overlay.py       # Main application window
└── recordings/          # Saved audio files
```

## Configuration

Edit `config/profiles.json` to customize your profile:

```json
{
  "default": {
    "name": "Your Name - Role",
    "summary": "Brief professional summary",
    "voice": "Your communication style",
    "skills": ["skill1", "skill2", "skill3"],
    "hero_stories": [
      {
        "tag": "situation_type",
        "title": "Achievement title",
        "summary": "Brief story of your accomplishment"
      }
    ]
  }
}
```

## Requirements

- Python 3.8+
- Microphone access
- Azure OpenAI account
- Internet connection for AI features

## Keyboard Shortcuts

- **Enter**: Generate answer from current question
- **Ctrl+L**: Clear question and answer fields

## Tips

- Speak clearly and close to your microphone for best transcription
- Add relevant job description context for more targeted responses
- Use generated answers as starting points - personalize them with your own examples
- Practice the suggested responses out loud to make them sound natural

## Troubleshooting

- **Audio issues**: Check microphone permissions and device settings
- **Transcription problems**: Ensure clear speech and minimal background noise
- **AI errors**: Verify Azure OpenAI credentials and internet connection
- **Window not visible**: Check if overlay is behind other windows (always-on-top enabled)