# ISO - AI Assistant (Project PF Lab Semester 2)

ISO is an AI-powered voice assistant, functioning similar to a personalized desktop companion. It uses speech recognition to listen to your voice, processes intents to perform tasks like searching Google, opening YouTube, or telling jokes, and responds via text-to-speech. For conversational and general queries, it utilizes the Gemini and Grok AI APIs.

The interface features a dynamic waveform visualization that responds to audio input, wrapped in a blue circle, along with standard "Start Call" (Green) and "End Call" (Red) buttons.

## Prerequisites

Before installing the Python dependencies, you may need to install system-level packages for audio processing.

### For Ubuntu/Debian:
```bash
sudo apt-get update
sudo apt-get install python3-pyaudio portaudio19-dev
```

### For macOS:
```bash
brew install portaudio
```

### For Windows:
Usually, `pip install pyaudio` will grab the precompiled wheels without needing extra system installations.

## Installation

1. Clone or download this repository.
2. Install the required Python packages:
   ```bash
   pip install -r requirements.txt
   ```

## Configuration

To use the AI conversational features, you must set your API keys as environment variables.

### Linux/macOS
```bash
export GEMINI_API_KEY="your_gemini_api_key_here"
export GROK_API_KEY="your_grok_api_key_here"
```

### Windows (Command Prompt)
```cmd
set GEMINI_API_KEY="your_gemini_api_key_here"
set GROK_API_KEY="your_grok_api_key_here"
```

### Windows (PowerShell)
```powershell
$env:GEMINI_API_KEY="your_gemini_api_key_here"
$env:GROK_API_KEY="your_grok_api_key_here"
```

*Note: The assistant prioritizes Gemini. If it is unavailable or the key is not provided, it falls back to Grok.*

## Running the Application

To start the assistant, run:
```bash
python main.py
```

- Click the green **Start Call** button to begin the listening loop and audio visualization.
- Speak commands like:
  - *"Hello"*
  - *"Open YouTube"*
  - *"Search Google for..."*
  - *"Tell me a joke"*
- Any other queries will be delegated to the AI handler for a conversational response.
- Click the red **End Call** button to stop listening and close the application.
