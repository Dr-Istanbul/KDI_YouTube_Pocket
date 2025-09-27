import yt_dlp
import kivy
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.popup import Popup
from kivy.uix.progressbar import ProgressBar
import os
import json

# Define download history file
HISTORY_FILE = "download_history.json"
DOWNLOAD_FOLDER = os.path.join(os.path.expanduser("~"), "KDI YouTube Pocket")
os.makedirs(DOWNLOAD_FOLDER, exist_ok=True)

def get_video_info(url):
    """Fetch video size and title before download."""
    ydl_opts = {'noplaylist': True}
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            print("Video Info:", info)  # Debugging: Print the full info dictionary
            filesize = info.get('filesize') or info.get('filesize_approx')
            return filesize, info.get('title')
    except Exception as e:
        print("Error fetching video info:", e)  # Debugging: Print the exception
        return None, None

def download_video(url):
    """Download the video and update progress."""
    file_size, title = get_video_info(url)
    if not title:
        show_popup("Error", "Invalid or unavailable video.")
        return

    save_path = os.path.join(DOWNLOAD_FOLDER, f"{title}.mp4")
    
    def hook(d):
        if d['status'] == 'downloading':
            if file_size:
                progress = int(d['downloaded_bytes'] / file_size * 100)
            else:
                progress = 0  # Fallback if file_size is not available
            progress_bar.value = progress
            progress_label.text = f"Downloading: {progress}%"
        elif d['status'] == 'finished':
            # Check if the file is actually MP4
            if not save_path.endswith('.mp4'):
                show_popup("Warning", "Video downloaded in a non-MP4 format.")
            else:
                show_popup("Success", "Download Complete!")
            save_to_history(title, url)
    
    ydl_opts = {
        'noplaylist': True,
        'outtmpl': save_path,
        'progress_hooks': [hook],
        'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',  # Force MP4 format
    }
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
    except Exception as e:
        show_popup("Error", f"Download failed: {e}")

def show_popup(title, message):
    """Display a popup with a title and message."""
    popup = Popup(title=title, content=Label(text=message), size_hint=(0.5, 0.5))
    popup.open()

def save_to_history(title, url):
    """Save download history."""
    history = load_history()
    history.append({"title": title, "url": url})
    with open(HISTORY_FILE, "w") as f:
        json.dump(history, f)

def load_history():
    """Load download history."""
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "r") as f:
            return json.load(f)
    return []

class YouTubeDownloaderApp(App):
    def build(self):
        self.title = "KDI YouTube Pocket"
        global progress_bar, progress_label

        layout = BoxLayout(orientation='vertical', padding=10, spacing=10)
        
        self.url_input = TextInput(hint_text="Paste YouTube URL here", multiline=False)
        self.download_button = Button(text="Download", on_press=self.start_download)
        self.history_button = Button(text="View History", on_press=self.show_history)
        
        progress_bar = ProgressBar(max=100)
        progress_label = Label(text="Download Progress: 0%")
        
        layout.add_widget(Label(text="Enter YouTube URL:"))
        layout.add_widget(self.url_input)
        layout.add_widget(self.download_button)
        layout.add_widget(self.history_button)
        layout.add_widget(progress_bar)
        layout.add_widget(progress_label)
        
        return layout

    def start_download(self, instance):
        url = self.url_input.text.strip()
        if not url:
            show_popup("Error", "Please enter a YouTube URL")
            return
        download_video(url)
    
    def show_history(self, instance):
        history = load_history()
        if not history:
            show_popup("History", "No downloads yet.")
            return
        history_text = "\n".join([f"{item['title']} ({item['url']})" for item in history])
        show_popup("Download History", history_text)

if __name__ == "__main__":
    YouTubeDownloaderApp().run()