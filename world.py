import tkinter as tk
from tkinter import ttk
from datetime import datetime
import pytz
from PIL import Image, ImageTk
import math

# ---------------- COUNTRY DATA ---------------- #
countries = {
    "India": {
        "timezone": "Asia/Kolkata",
        "capital": "New Delhi",
        "population": "1.4 Billion",
        "currency": "Indian Rupee (INR)",
        "fact": "India has the world's largest democracy.",
        "color": "#FF9933",
        "flag": "https://flagcdn.com/w320/in.png"
    },
    "United States": {
        "timezone": "America/New_York",
        "capital": "Washington, D.C.",
        "population": "331 Million",
        "currency": "US Dollar (USD)",
        "fact": "The USA has 50 states.",
        "color": "#00BFFF",
        "flag": "https://flagcdn.com/w320/us.png"
    },
    "Japan": {
        "timezone": "Asia/Tokyo",
        "capital": "Tokyo",
        "population": "125 Million",
        "currency": "Yen (JPY)",
        "fact": "Japan has over 6,800 islands.",
        "color": "#FF3366",
        "flag": "https://flagcdn.com/w320/jp.png"
    },
    "United Kingdom": {
        "timezone": "Europe/London",
        "capital": "London",
        "population": "67 Million",
        "currency": "Pound Sterling (GBP)",
        "fact": "Big Ben is actually the bell.",
        "color": "#3366FF",
        "flag": "https://flagcdn.com/w320/gb.png"
    },
    "Australia": {
        "timezone": "Australia/Sydney",
        "capital": "Canberra",
        "population": "25 Million",
        "currency": "Australian Dollar (AUD)",
        "fact": "Australia has more kangaroos than people.",
        "color": "#00FFFF",
        "flag": "https://flagcdn.com/w320/au.png"
    },
    "Canada": {
        "timezone": "America/Toronto",
        "capital": "Ottawa",
        "population": "38 Million",
        "currency": "Canadian Dollar (CAD)",
        "fact": "Canada has the longest coastline in the world.",
        "color": "#FF0000",
        "flag": "https://flagcdn.com/w320/ca.png"
    }
}

# ---------------- MAIN WINDOW ---------------- #
root = tk.Tk()
root.title("🌍 Futuristic World Data Widget")
root.geometry("600x370")
root.configure(bg="#0A0F1E")

selected_country = tk.StringVar(value="India")

# ---------------- HEADER ---------------- #
header = tk.Label(root, text="🌍 WORLD DATA WIDGET",
                  font=("Orbitron", 20, "bold"),
                  fg="#00FFFF", bg="#0A0F1E")
header.pack(pady=10)

# ---------------- DROPDOWN ---------------- #
dropdown = ttk.Combobox(root, textvariable=selected_country,
                        values=list(countries.keys()),
                        font=("Arial", 12))
dropdown.pack(pady=10)

# ---------------- FLAG ---------------- #
flag_label = tk.Label(root, bg="#0A0F1E")
flag_label.pack(pady=10)

# ---------------- INFO FRAME ---------------- #
info_frame = tk.Frame(root, bg="#0A0F1E")
info_frame.pack(pady=10)

time_label = tk.Label(info_frame, font=("Consolas", 16),
                      fg="#00FFFF", bg="#0A0F1E")
time_label.pack()

capital_label = tk.Label(info_frame, fg="white", bg="#0A0F1E")
capital_label.pack()

population_label = tk.Label(info_frame, fg="white", bg="#0A0F1E")
population_label.pack()

currency_label = tk.Label(info_frame, fg="white", bg="#0A0F1E")
currency_label.pack()

fact_label = tk.Label(info_frame, fg="#AAAAAA", bg="#0A0F1E",
                      wraplength=500, justify="center")
fact_label.pack(pady=10)

# ---------------- TIME UPDATE ---------------- #
def update_time():
    country = countries[selected_country.get()]
    timezone = pytz.timezone(country["timezone"])
    current_time = datetime.now(timezone).strftime("%H:%M:%S")
    time_label.config(text=f"🕒 Time: {current_time}")
    root.after(1000, update_time)

# ---------------- UPDATE DATA ---------------- #
def update_data(event=None):
    country = countries[selected_country.get()]

    root.configure(bg="#0A0F1E")
    header.config(fg=country["color"])

    capital_label.config(text=f"Capital: {country['capital']}")
    population_label.config(text=f"Population: {country['population']}")
    currency_label.config(text=f"Currency: {country['currency']}")
    fact_label.config(text=f"Fact: {country['fact']}")

    # Load flag
    try:
        import urllib.request
        from io import BytesIO
        response = urllib.request.urlopen(country["flag"])
        img_data = response.read()
        img = Image.open(BytesIO(img_data)).resize((120, 80))
        flag = ImageTk.PhotoImage(img)
        flag_label.config(image=flag)
        flag_label.image = flag
    except:
        pass

dropdown.bind("<<ComboboxSelected>>", update_data)

# ---------------- START ---------------- #
update_data()
update_time()

root.mainloop()