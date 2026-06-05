import pyttsx3
import speech_recognition as sr
import webbrowser
import threading
import time
from ai_handler import AIHandler

class Assistant:
    def __init__(self, status_callback=None):
        self.ai = AIHandler()
        self.recognizer = sr.Recognizer()

        # Initialize text-to-speech engine
        self.engine = pyttsx3.init()
        voices = self.engine.getProperty('voices')
        # Try to find a good voice (optional)
        for voice in voices:
            if "female" in voice.name.lower() or "zira" in voice.name.lower():
                self.engine.setProperty('voice', voice.id)
                break
        self.engine.setProperty('rate', 160) # Slightly slower for better clarity

        self.is_running = False
        self.status_callback = status_callback

    def _update_status(self, text):
        if self.status_callback:
            self.status_callback(text)

    def speak(self, text: str):
        """Speak the given text using pyttsx3."""
        print(f"ISO: {text}")
        self._update_status(f"ISO: {text}")
        self.engine.say(text)
        self.engine.runAndWait()

    def listen(self) -> str:
        """Listen to user's voice and convert it to text."""
        with sr.Microphone() as source:
            self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
            self._update_status("Listening...")
            print("\nListening...")
            try:
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=10)
                self._update_status("Recognizing...")
                print("Recognizing...")
                text = self.recognizer.recognize_google(audio)
                print(f"User: {text}")
                self._update_status(f"User: {text}")
                return text.lower()
            except sr.WaitTimeoutError:
                pass
            except sr.UnknownValueError:
                self._update_status("Sorry, I didn't catch that.")
                # self.speak("Sorry, I didn't catch that.")
            except sr.RequestError as e:
                self._update_status("Speech recognition service unavailable.")
                print(f"Could not request results; {e}")
            return ""

    def handle_command(self, text: str):
        """Handle predefined commands or fallback to AI."""
        if not text:
            return

        if "hello" in text or "hi" in text or "hey" in text:
            self.speak("Hello! I am ISO, your personal assistant. How can I help you today?")
        elif "open youtube" in text:
            self.speak("Opening YouTube")
            webbrowser.open("https://www.youtube.com")
        elif "open google" in text:
            self.speak("Opening Google")
            webbrowser.open("https://www.google.com")
        elif "search youtube for" in text:
            query = text.replace("search youtube for", "").strip()
            self.speak(f"Searching YouTube for {query}")
            webbrowser.open(f"https://www.youtube.com/results?search_query={query.replace(' ', '+')}")
        elif "search google for" in text or "search for" in text:
            query = text.replace("search google for", "").replace("search for", "").strip()
            self.speak(f"Searching Google for {query}")
            webbrowser.open(f"https://www.google.com/search?q={query.replace(' ', '+')}")
        elif "tell me a joke" in text or "joke" in text:
            self._update_status("Thinking of a joke...")
            joke = self.ai.generate_response("Tell me a short, funny joke.")
            self.speak(joke)
        elif "quit" in text or "exit" in text or "stop" in text:
            self.speak("Goodbye!")
            self.is_running = False
        else:
            self._update_status("Thinking...")
            # Delegate to AI for general conversation
            # To keep context simple, just send the current prompt
            # For a more advanced version, maintain a conversation history
            response = self.ai.generate_response(text)
            self.speak(response)

    def start_loop(self):
        """Start the continuous listening loop."""
        self.is_running = True
        self.speak("Hello. I am ISO, ready for your commands.")

        while self.is_running:
            text = self.listen()
            if text:
                self.handle_command(text)
            time.sleep(0.1) # Small pause to prevent CPU hogging

    def stop(self):
        """Stop the assistant loop."""
        self.is_running = False
