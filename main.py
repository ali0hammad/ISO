import tkinter as tk
import pyaudio
import numpy as np
import threading
import math
from core import Assistant

class GUI:
    def __init__(self, root):
        self.root = root
        self.root.title("ISO - AI Assistant")
        self.root.geometry("400x550")
        self.root.configure(bg="#1a1a1a") # Dark background
        self.root.resizable(False, False)

        # Title Label
        self.title_label = tk.Label(self.root, text="ISO", font=("Helvetica", 24, "bold"), bg="#1a1a1a", fg="white")
        self.title_label.pack(pady=20)

        # Status Label
        self.status_label = tk.Label(self.root, text="Ready", font=("Helvetica", 12), bg="#1a1a1a", fg="#cccccc", wraplength=350)
        self.status_label.pack(pady=10)

        # Canvas for Audio Visualization
        self.canvas_width = 300
        self.canvas_height = 300
        self.canvas = tk.Canvas(self.root, width=self.canvas_width, height=self.canvas_height, bg="#1a1a1a", highlightthickness=0)
        self.canvas.pack(pady=10)

        # Draw the blue circle
        self.center_x = self.canvas_width // 2
        self.center_y = self.canvas_height // 2
        self.radius = 120
        self.canvas.create_oval(self.center_x - self.radius, self.center_y - self.radius,
                                self.center_x + self.radius, self.center_y + self.radius,
                                outline="#00aaff", width=4)

        # Buttons Frame
        self.btn_frame = tk.Frame(self.root, bg="#1a1a1a")
        self.btn_frame.pack(pady=20)

        # Start Button (Green)
        self.start_btn = tk.Button(self.btn_frame, text="Start Call", font=("Helvetica", 12, "bold"),
                                   bg="#28a745", fg="white", activebackground="#218838", activeforeground="white",
                                   width=10, command=self.start_assistant)
        self.start_btn.grid(row=0, column=0, padx=20)

        # End Button (Red)
        self.end_btn = tk.Button(self.btn_frame, text="End Call", font=("Helvetica", 12, "bold"),
                                 bg="#dc3545", fg="white", activebackground="#c82333", activeforeground="white",
                                 width=10, command=self.stop_assistant)
        self.end_btn.grid(row=0, column=1, padx=20)
        self.end_btn.config(state=tk.DISABLED)

        # PyAudio setup for visualization
        self.CHUNK = 1024
        self.FORMAT = pyaudio.paInt16
        self.CHANNELS = 1
        self.RATE = 44100
        self.p = pyaudio.PyAudio()
        self.stream = None
        self.is_visualizing = False

        # Assistant setup
        self.assistant = Assistant(status_callback=self.update_status)
        self.assistant_thread = None

        # Handle window close
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

    def update_status(self, text):
        """Update the status label from the assistant thread."""
        self.root.after(0, lambda: self.status_label.config(text=text))

    def start_assistant(self):
        """Start the assistant and audio visualization."""
        self.start_btn.config(state=tk.DISABLED)
        self.end_btn.config(state=tk.NORMAL)

        # Start visualization
        self.is_visualizing = True
        try:
            self.stream = self.p.open(format=self.FORMAT,
                                      channels=self.CHANNELS,
                                      rate=self.RATE,
                                      input=True,
                                      frames_per_buffer=self.CHUNK)
            self.update_waveform()
        except Exception as e:
            print(f"Error opening audio stream for visualization: {e}")

        # Start Assistant in a background thread
        if not self.assistant_thread or not self.assistant_thread.is_alive():
            self.assistant_thread = threading.Thread(target=self.assistant.start_loop)
            self.assistant_thread.daemon = True
            self.assistant_thread.start()

    def stop_assistant(self):
        """Stop the assistant and quit the application."""
        self.start_btn.config(state=tk.NORMAL)
        self.end_btn.config(state=tk.DISABLED)

        # Stop assistant
        self.assistant.stop()

        # Stop visualization
        self.is_visualizing = False
        if self.stream:
            self.stream.stop_stream()
            self.stream.close()
            self.stream = None

        # Clear waveform
        self.canvas.delete("waveform")

        # Instead of just stopping, let's quit as requested
        self.on_closing()

    def update_waveform(self):
        """Read audio data and draw the waveform inside the circle."""
        if not self.is_visualizing or not self.stream:
            return

        try:
            data = np.frombuffer(self.stream.read(self.CHUNK, exception_on_overflow=False), dtype=np.int16)

            # Clear previous waveform
            self.canvas.delete("waveform")

            # Normalize and scale data
            peak = np.abs(data).max()
            # Scale factor to keep waveform mostly inside the circle (radius 120)
            # A completely silent room might have peak ~100. Speaking might be 5000-15000.
            # Max int16 is 32768.
            scale = 100.0 / 32768.0

            # We want to draw a horizontal line graph in the center of the circle
            points = []
            num_points = 100 # Draw fewer points for smoother look
            step = len(data) // num_points

            x_start = self.center_x - self.radius + 10
            x_end = self.center_x + self.radius - 10
            x_step = (x_end - x_start) / num_points

            for i in range(num_points):
                idx = i * step
                # Get a small chunk to find local max
                chunk = data[idx:idx+step]
                val = np.mean(np.abs(chunk)) if len(chunk) > 0 else 0

                # Dynamic scaling based on volume
                y_offset = val * scale * 5  # arbitrary multiplier for visibility

                # Keep it bounded
                y_offset = min(y_offset, self.radius - 10)

                x = x_start + (i * x_step)
                # Alternate up and down or just draw a mirrored wave
                # We will draw a continuous line
                points.append(x)
                points.append(self.center_y - y_offset)

            # To make it look like a mirror/audio recorder wave, we could draw polygons or multiple lines
            # Let's draw a simple connected line
            if len(points) >= 4:
                self.canvas.create_line(*points, fill="#00aaff", width=2, tags="waveform", smooth=True)

                # Mirrored bottom
                bottom_points = []
                for i in range(0, len(points), 2):
                    bottom_points.append(points[i])
                    # Mirror y around center
                    dy = self.center_y - points[i+1]
                    bottom_points.append(self.center_y + dy)
                self.canvas.create_line(*bottom_points, fill="#00aaff", width=2, tags="waveform", smooth=True)

        except Exception as e:
            print(f"Waveform error: {e}")

        # Schedule next update
        if self.is_visualizing:
            self.root.after(50, self.update_waveform)

    def on_closing(self):
        """Handle cleanup when closing the window."""
        self.is_visualizing = False
        self.assistant.stop()
        if self.stream:
            try:
                self.stream.stop_stream()
                self.stream.close()
            except:
                pass
        self.p.terminate()
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = GUI(root)
    root.mainloop()
