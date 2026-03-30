from tkinter import *
from tkinter import ttk
import yt_dlp
import os

def init_placeholder(input: Entry, val: str):
    input.config(foreground='grey')
    input.insert(0, val)

    def on_focus_in(event):
        if input.get() != val:
            return

        input.delete(0, END)
        input.config(foreground='black')
    
    input.bind("<FocusIn>", on_focus_in)

def download_button(path: str = os.path.join(os.getcwd(), 'videos'),format: str = "mp3"):
    URL = url_input.get()
    ipv4 = ip_input.get()

    if not URL or not ipv4:
        print("Empty values")
        return
    
    ytld_options = {
        'format': 'bestaudio/best',
        'outtmpl': os.path.join(path, '%(title)s.%(ext)s'),
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': format, 
            'preferredquality': '192',
        }],
        
        'noplaylist': True,
        'quiet': False,
        'no_warnings': False,
    }
    
    with yt_dlp.YoutubeDL(ytld_options) as yt:
        info = yt.extract_info(URL, download=True)
        title = info.get('title', 'music')

        final_path = os.path.join(path, f"{title}.{format}")
        return final_path


root = Tk()
root.title("Youtube Downloader")

frm = ttk.Frame(root, padding=200)
frm.pack()

ttk.Label(frm, text="Youtube Downloader", padding=20).pack()
ttk.Label(frm, text="URL").pack()
url_input = ttk.Entry(frm)
init_placeholder(url_input, "URL")

url_input.pack(pady=20)
ip_input = ttk.Entry(frm,foreground='red')
init_placeholder(ip_input, "Private IPv4")
ip_input.pack()
ttk.Button(frm, text="Download", command=download_button).pack()

root.mainloop()