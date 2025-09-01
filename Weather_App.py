"""
Advanced Tkinter Weather App – Creative UI with Dynamic Colors
pip install requests pillow
"""

import os
import threading
import requests
from io import BytesIO
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk

# --------- CONFIG ----------
API_KEY = os.getenv('ac7828d30c03f54064f31fe16d6908c4') or 'ac7828d30c03f54064f31fe16d6908c4'
OW_CURRENT = "https://api.openweathermap.org/data/2.5/weather"
OW_FORECAST = "https://api.openweathermap.org/data/2.5/forecast"
ICON_URL = "https://openweathermap.org/img/wn/{}@2x.png"

# Keep references to PhotoImage objects
_image_cache = {}
_forecast_item_images = []

# ---------- UTILS ----------
def kelvin_to_c(k): return k - 273.15
def c_to_f(c): return (c * 9/5) + 32
def format_temp(kelvin, units):
    c = kelvin_to_c(kelvin)
    return f"{c:.1f}°C" if units == "C" else f"{c_to_f(c):.1f}°F"
def epoch_to_local(dt_epoch, tz_offset_seconds=0):
    return datetime.utcfromtimestamp(dt_epoch + tz_offset_seconds)

# ---------- API ----------
def fetch_current_weather_by_city(city):
    r = requests.get(OW_CURRENT, params={"q": city, "appid": API_KEY}, timeout=10)
    r.raise_for_status()
    return r.json()

def fetch_forecast_by_city(city):
    r = requests.get(OW_FORECAST, params={"q": city, "appid": API_KEY}, timeout=10)
    r.raise_for_status()
    return r.json()

def detect_location_by_ip():
    try:
        r = requests.get("http://ip-api.com/json", timeout=8)
        r.raise_for_status()
        data = r.json()
        if data.get("status") == "success":
            return data.get("city")
    except Exception:
        return None

def fetch_icon_image(icon_code):
    if icon_code in _image_cache:
        return _image_cache[icon_code]
    try:
        r = requests.get(ICON_URL.format(icon_code), timeout=8)
        r.raise_for_status()
        img = Image.open(BytesIO(r.content)).convert("RGBA")
        photo = ImageTk.PhotoImage(img)
        _image_cache[icon_code] = photo
        return photo
    except Exception:
        return None

# ---------- THEME ----------
def apply_custom_theme(root):
    style = ttk.Style(root)
    style.theme_use("clam")

    root.configure(bg="#1e1e2f")

    style.configure("TFrame", background="#1e1e2f")
    style.configure("Card.TFrame", background="#2d2d44", relief="ridge", borderwidth=1)

    style.configure("TLabel", background="#1e1e2f", foreground="#f0f0f0", font=("Segoe UI", 10))
    style.configure("Card.TLabel", background="#2d2d44", foreground="#f0f0f0", font=("Segoe UI", 11))

    style.configure("Accent.TButton", background="#4cc9f0", foreground="black", font=("Segoe UI", 10, "bold"), padding=6)
    style.map("Accent.TButton", background=[("active", "#38bdf8")])

    style.configure("TButton", background="#3a3a5c", foreground="white", padding=6)
    style.map("TButton", background=[("active", "#50507a")])

def set_theme_by_weather(condition):
    """Dynamically change colors based on weather type."""
    condition = condition.lower()
    if "clear" in condition:
        bg_main, bg_card, accent = "#ffe66d", "#ffdd57", "#ffba08"
        fg = "#000000"
    elif "cloud" in condition:
        bg_main, bg_card, accent = "#b0bec5", "#90a4ae", "#78909c"
        fg = "#000000"
    elif "rain" in condition or "drizzle" in condition:
        bg_main, bg_card, accent = "#4cc9f0", "#3a86ff", "#0077b6"
        fg = "#ffffff"
    elif "snow" in condition:
        bg_main, bg_card, accent = "#e0f7fa", "#b2ebf2", "#81d4fa"
        fg = "#000000"
    else:
        bg_main, bg_card, accent = "#1e1e2f", "#2d2d44", "#4cc9f0"
        fg = "#ffffff"

    root.configure(bg=bg_main)
    style.configure("TFrame", background=bg_main)
    style.configure("Card.TFrame", background=bg_card)
    style.configure("TLabel", background=bg_main, foreground=fg)
    style.configure("Card.TLabel", background=bg_card, foreground=fg)
    style.configure("Accent.TButton", background=accent, foreground=fg)
    style.configure("TButton", background=accent, foreground=fg)

# ---------- GUI ----------
root = tk.Tk()
root.title("Weather • Creative Tkinter")
root.geometry("780x540")
root.minsize(700, 480)

style = ttk.Style(root)
apply_custom_theme(root)

city_var = tk.StringVar()
units_var = tk.StringVar(value="C")
status_var = tk.StringVar(value="Enter a city and press Search")

# Top Frame
top_frame = ttk.Frame(root, padding=(12, 8))
top_frame.pack(side=tk.TOP, fill=tk.X)

entry = ttk.Entry(top_frame, textvariable=city_var, font=("Segoe UI", 12))
entry.pack(side=tk.LEFT, padx=(0,8), fill=tk.X, expand=True)

search_btn = ttk.Button(top_frame, text="Search", style="Accent.TButton")
search_btn.pack(side=tk.LEFT, padx=6)

detect_btn = ttk.Button(top_frame, text="Detect My Location", style="Accent.TButton")
detect_btn.pack(side=tk.LEFT, padx=6)

units_frame = ttk.Frame(top_frame)
units_frame.pack(side=tk.LEFT, padx=10)
ttk.Radiobutton(units_frame, text="°C", variable=units_var, value="C").pack(side=tk.LEFT)
ttk.Radiobutton(units_frame, text="°F", variable=units_var, value="F").pack(side=tk.LEFT)

status_lbl = ttk.Label(root, textvariable=status_var, padding=(12,6))
status_lbl.pack(side=tk.TOP, fill=tk.X)

content = ttk.Frame(root, padding=12)
content.pack(fill=tk.BOTH, expand=True)

# Left: Current Weather
left = ttk.Frame(content)
left.pack(side=tk.LEFT, fill=tk.Y, padx=(0,12))

current_card = ttk.Frame(left, style="Card.TFrame", padding=12)
current_card.pack(fill=tk.BOTH, expand=False)

loc_lbl = ttk.Label(current_card, text="—", style="Card.TLabel", font=("Segoe UI", 16, "bold"))
loc_lbl.pack(anchor=tk.W)
time_lbl = ttk.Label(current_card, text="", style="Card.TLabel", font=("Segoe UI", 10))
time_lbl.pack(anchor=tk.W, pady=(0,8))
icon_lbl = ttk.Label(current_card, style="Card.TLabel")
icon_lbl.pack()
temp_lbl = ttk.Label(current_card, text="", style="Card.TLabel", font=("Segoe UI", 26, "bold"))
temp_lbl.pack()
desc_lbl = ttk.Label(current_card, text="", style="Card.TLabel", font=("Segoe UI", 12))
desc_lbl.pack()

details_frame = ttk.Frame(current_card, style="Card.TFrame")
details_frame.pack(pady=(8,0), anchor=tk.W)
humidity_lbl = ttk.Label(details_frame, text="", style="Card.TLabel")
humidity_lbl.pack(anchor=tk.W)
wind_lbl = ttk.Label(details_frame, text="", style="Card.TLabel")
wind_lbl.pack(anchor=tk.W)
pressure_lbl = ttk.Label(details_frame, text="", style="Card.TLabel")
pressure_lbl.pack(anchor=tk.W)

# Right: Forecast
right = ttk.Frame(content)
right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

forecast_card = ttk.Frame(right, style="Card.TFrame", padding=8)
forecast_card.pack(fill=tk.BOTH, expand=True)

f_title = ttk.Label(forecast_card, text="5-day / 3-hour Forecast", style="Card.TLabel", font=("Segoe UI", 12, "bold"))
f_title.pack(anchor=tk.W)

canvas = tk.Canvas(forecast_card, borderwidth=0, highlightthickness=0, height=360, bg="#2d2d44")
scrollbar = ttk.Scrollbar(forecast_card, orient="vertical", command=canvas.yview)
forecast_panel = ttk.Frame(canvas, style="Card.TFrame")
forecast_panel.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
canvas.create_window((0,0), window=forecast_panel, anchor="nw")
canvas.configure(yscrollcommand=scrollbar.set)
canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

# ---------- CORE ----------
def set_status(text): status_var.set(text)
def clear_current_display():
    loc_lbl.config(text="—"); time_lbl.config(text=""); icon_lbl.config(image="")
    temp_lbl.config(text=""); desc_lbl.config(text=""); humidity_lbl.config(text="")
    wind_lbl.config(text=""); pressure_lbl.config(text="")

def show_error(msg):
    set_status(msg)
    messagebox.showerror("Error", msg)

def display_current_and_forecast(current_json, forecast_json, units="C"):
    try:
        city_name = f"{current_json.get('name')}, {current_json['sys'].get('country')}"
        tz_offset = current_json.get("timezone", 0)
        dt = epoch_to_local(current_json.get("dt", 0), tz_offset)
        loc_lbl.config(text=city_name)
        time_lbl.config(text=f"As of {dt.strftime('%Y-%m-%d %H:%M')}")
        weather = current_json["weather"][0]
        set_theme_by_weather(weather.get("main", ""))  # Dynamic theme change
        icon_code = weather.get("icon")
        img = fetch_icon_image(icon_code)
        icon_lbl.config(image=img if img else ""); icon_lbl.image = img
        temp_lbl.config(text=format_temp(current_json["main"]["temp"], units))
        desc_lbl.config(text=weather.get("description", "").title())
        humidity_lbl.config(text=f"Humidity: {current_json['main'].get('humidity')}%")
        wind_lbl.config(text=f"Wind: {current_json.get('wind', {}).get('speed')} m/s")
        pressure_lbl.config(text=f"Pressure: {current_json['main'].get('pressure')} hPa")

        for w in forecast_panel.winfo_children(): w.destroy()
        _forecast_item_images.clear()
        items = forecast_json.get("list", [])
        if not items:
            ttk.Label(forecast_panel, text="No forecast data available.", style="Card.TLabel").pack()
            return

        for idx, blk in enumerate(items):
            bg_style = "Card.TFrame"
            frame = ttk.Frame(forecast_panel, padding=6, style=bg_style)
            frame.pack(fill=tk.X, padx=4, pady=4)
            ts = epoch_to_local(blk.get("dt", 0), tz_offset)
            ttk.Label(frame, text=ts.strftime("%a %d %b %H:%M"), style="Card.TLabel").pack(side=tk.LEFT, padx=(2,10))
            wc = blk["weather"][0]
            imgf = fetch_icon_image(wc.get("icon"))
            if imgf:
                lbl_img = ttk.Label(frame, image=imgf, style="Card.TLabel")
                lbl_img.image = imgf; lbl_img.pack(side=tk.LEFT, padx=(0,10))
                _forecast_item_images.append(imgf)
            ttk.Label(frame, text=format_temp(blk["main"]["temp"], units), style="Card.TLabel", width=12).pack(side=tk.LEFT)
            ttk.Label(frame, text=wc.get("description", "").title(), style="Card.TLabel").pack(side=tk.LEFT, padx=(8,10))
            ttk.Label(frame, text=f"Humidity: {blk['main'].get('humidity')}%", style="Card.TLabel").pack(side=tk.LEFT, padx=(10,6))
    except Exception as e:
        show_error(f"Error displaying data: {e}")

def perform_search(city):
    def job():
        try:
            set_status("Fetching weather...")
            clear_current_display()
            current = fetch_current_weather_by_city(city)
            forecast = fetch_forecast_by_city(city)
            root.after(0, lambda: display_current_and_forecast(current, forecast, units=units_var.get()))
            set_status(f"Showing weather for {current.get('name')}, {current['sys'].get('country')}")
        except Exception as e:
            root.after(0, lambda: show_error(f"Failed to fetch weather: {e}"))
    threading.Thread(target=job, daemon=True).start()

def on_search_click():
    city = city_var.get().strip()
    if not city:
        messagebox.showinfo("Input", "Please enter a city name.")
        return
    perform_search(city)

def on_detect_click():
    set_status("Detecting location...")
    def job():
        city = detect_location_by_ip()
        if city:
            root.after(0, lambda: city_var.set(city))
            root.after(0, lambda: perform_search(city))
        else:
            root.after(0, lambda: show_error("Could not detect location."))
    threading.Thread(target=job, daemon=True).start()

def on_units_change(*_):
    if city_var.get().strip():
        perform_search(city_var.get().strip())

# Bind
search_btn.config(command=on_search_click)
detect_btn.config(command=on_detect_click)
units_var.trace_add("write", on_units_change)
entry.bind("<Return>", lambda e: on_search_click())

set_status("Ready — enter a city and click Search")

root.mainloop()
