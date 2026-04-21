from tkinter import *
from tkinter import ttk
from tkinter import messagebox
from tkinter import filedialog
import yt_dlp
import os
import threading
from functools import partial
import sys
import requests
import urllib.parse

save_type = "local"

def init_placeholder(input: Entry, val: str):
    input.config(foreground='grey')
    input.insert(0,val)

    def on_focus_in(event):
        if input.get() != val:
            return

        input.delete(0, END)
        input.config(foreground='black')
    
    def on_focus_out(event):
        if not input.get():
            init_placeholder(input, val)
    
    input.bind("<FocusIn>", on_focus_in)
    input.bind("<FocusOut>", on_focus_out)

def on_save_type_change(event):
    global save_type
    save_type = combo_save_type.get()
    if save_type == "local":
        ip_input.grid_remove()
        port_label.grid_remove()
        port_input.grid_remove()
    else:
        ip_input.grid()
        port_label.grid()
        port_input.grid()
        
        init_placeholder(ip_input, "Private IPv4")
        port_input.insert(0, "8080")

def download_process(URL: str, path: str, format: str):
    if getattr(sys, 'frozen', False):
        base = sys._MEIPASS
    else:
        base = os.path.dirname(os.path.abspath(__file__))
    
    ffmpeg_path = os.path.join(base, 'ffmpeg.exe')

    ytld_options = {
        'format': 'bestaudio/best',
        'http_headers': {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
                        'AppleWebKit/537.36 (KHTML, like Gecko) '
                        'Chrome/122.0.0.0 Safari/537.36',
            'Accept-Language': 'es-ES,es;q=0.9,en;q=0.8',
        },
        'extractor_args': {
            'youtube': {
                'player_client': ['web', 'android'],  # fallback entre clientes
                'skip': ['configs'],                  # reduce llamadas innecesarias
                'js_runtimes': ['node'],
            }
        },
        'sleep_interval': 2,
        'max_sleep_interval': 6,
        'concurrency_fragment_downloads': 3,
        'rate_limit': 500000, #500 kB/s
        'ffmpeg_location': ffmpeg_path,
        'outtmpl': os.path.join(path, '%(title)s.%(ext)s'),
        'postprocessors': [
            {
                'key': 'FFmpegExtractAudio',
                'preferredcodec': format,
                'preferredquality': '192',
            }
        ],

        'noplaylist': True,
        'quiet': False,
    }
    
    try:
        with yt_dlp.YoutubeDL(ytld_options) as yt:
            info = yt.extract_info(URL, download=True)

        if save_type == "remote":
            ip = ip_input.get()
            port = port_input.get()

            file_path = info['requested_downloads'][0]['filepath']
            file_name = os.path.splitext(os.path.basename(file_path))[0]
            extension = os.path.splitext(file_path)[1].lstrip('.')

            device_endpoint = f"http://{ip}:{port}/upload"
            headers = {
                'Content-Type': 'application/octet-stream',
                'X-File-Name': urllib.parse.quote(file_name, encoding='utf-8'),
                'X-File-Extension': extension
            }

            with open(file_path, 'rb') as f:
                response = requests.post(device_endpoint, headers=headers, data=f)
                response.raise_for_status()

            os.remove(file_path)

        success_message = f"Download complete! on {path}" if save_type == "local" else f"Download complete and sent to {ip}:{port}"
        root.after(0, lambda: noti_label.config(text=success_message, foreground='green'))
    except Exception as e:
        root.after(0, lambda e=e: noti_label.config(text=f"Download failed! {e}", foreground='red'))
    finally:
        root.after(0, partial(progress_bar.grid_remove))
        root.after(0, partial(btn_download.config, state=NORMAL, text="Download"))

def download_button():
    URL = url_input.get()
    if not URL or URL == "URL":
        messagebox.showerror("Empty URL", "Please enter a valid URL", icon="error")
        return
    
    local_path = ""
    if save_type == "local":
        local_path = filedialog.askdirectory(title="Select a Folder")
    
    local_path = local_path if local_path else os.path.dirname(os.path.abspath(__file__))
    
    #UI download state
    btn_download.config(state=DISABLED, text="Downloading...")
    noti_label.config(text="")
    progress_bar.grid()
    progress_bar.start(15)
    
    thread = threading.Thread(target=download_process, args=(URL, local_path, combo_format.get()), daemon=True)
    thread.start()


root = Tk()
root.title("Youtube Downloader")
root.resizable(False, False)
root.geometry("500x550")

frm = ttk.Frame(root)
frm.grid(row=0, column=0)

root.grid_columnconfigure(0, weight=1)
frm.grid_columnconfigure(0, weight=1)

ttk.Label(frm, text="Youtube Downloader", padding=20).grid(row=0, column=0, columnspan=2)

ttk.Label(frm, text="Save Type").grid(row=1, column=0, sticky=W, padx=10)

combo_save_type = ttk.Combobox(frm, state="readonly", values=["local", "remote"])
combo_save_type.bind("<<ComboboxSelected>>", on_save_type_change)
combo_save_type.current(0)
combo_save_type.grid(row=1, column=1, padx=10, pady=5)

url_input = ttk.Entry(frm)
init_placeholder(url_input, "URL")
url_input.grid(row=2, column=0, columnspan=2, pady=20, padx=10, sticky=EW)

ip_input = ttk.Entry(frm, foreground='red')
ip_input.grid(row=3, column=0, columnspan=2, padx=10, sticky=EW)
ip_input.grid_remove()

port_label = ttk.Label(frm, text="Port")
port_label.grid(row=4, column=0, padx=10, sticky=W)
port_label.grid_remove()

port_input = ttk.Entry(frm)
port_input.grid(row=4, column=1, columnspan=1, pady=5)
port_input.grid_remove()

ttk.Label(frm, text="Audio Format").grid(row=5, column=0, padx=10, sticky=W)
combo_format = ttk.Combobox(frm, state="readonly", values=["mp3","wav","ogg","flac"])
combo_format.current(0)
combo_format.grid(row=5, column=1, padx=10, pady=5)

btn_download = ttk.Button(frm, text="Download", command=download_button)
btn_download.grid(row=6, column=0, columnspan=2, pady=20)

progress_bar = ttk.Progressbar(frm, orient=HORIZONTAL, length=200, mode='indeterminate')
progress_bar.grid(row=7, column=0, columnspan=2, pady=15)
progress_bar.grid_remove()

noti_label = ttk.Label(frm, text="", wraplength=450)
noti_label.grid(row=8, column=0, columnspan=2, pady=20)

root.mainloop()