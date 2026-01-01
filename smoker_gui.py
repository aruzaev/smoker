import tkinter as tk
from tkinter import ttk, messagebox
import os
import glob
import time

# Load the 1-Wire sensor drivers
os.system('modprobe w1-gpio')
os.system('modprobe w1-therm')

# Sensor detection
base_dir = '/sys/bus/w1/devices/'
try:
    device_folder = glob.glob(base_dir + '28*')[0]
    device_file = device_folder + '/w1_slave'
except IndexError:
    device_file = None

def read_temp_raw():
    if not device_file:
        return ["NO", "t=0"]
    with open(device_file, 'r') as f:
        lines = f.readlines()
    return lines

def read_temp():
    lines = read_temp_raw()
    while lines[0].strip()[-3:] != 'YES':
        time.sleep(0.1)
        lines = read_temp_raw()
    equals_pos = lines[1].find('t=')
    if equals_pos != -1:
        temp_string = lines[1][equals_pos+2:]
        temp_c = float(temp_string) / 1000.0
        return round(temp_c, 2)
    return None

# GUI Styles
LARGE_FONT = ("Helvetica", 18)
XL_FONT = ("Helvetica", 26, "bold")
BTN_STYLE = {"width": 24, "padding": 15}

class SmokerApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Smoker Controller")
        self.geometry("480x320")
        self.configure(bg="#1e1e1e")

        self.smoker_temp = tk.StringVar(value="-- °C")
        self.product_temp = tk.StringVar(value="-- °C")

        ttk.Label(self, text="Smoker Dashboard", font=XL_FONT).pack(pady=(15, 5))

        ttk.Label(self, text="T - Smoker:", font=LARGE_FONT).pack(pady=(5, 0))
        ttk.Label(self, textvariable=self.smoker_temp, font=LARGE_FONT, foreground="lime").pack()

        ttk.Label(self, text="T - Product:", font=LARGE_FONT).pack(pady=(10, 0))
        ttk.Label(self, textvariable=self.product_temp, font=LARGE_FONT, foreground="cyan").pack()

        ttk.Button(self, text="Menu", command=self.open_control_panel, **BTN_STYLE).pack(pady=20)

    def open_control_panel(self):
        ControlPanel(self)

    def update_temps(self):
        temp_c = read_temp()
        if temp_c is not None:
            self.smoker_temp.set(f"{temp_c} °C")
            self.product_temp.set(f"{temp_c} °C")
        else:
            self.smoker_temp.set("N/A")
            self.product_temp.set("N/A")
        self.after(2000, self.update_temps)

class ControlPanel(tk.Toplevel):
    def __init__(self, master):
        super().__init__(master)
        self.title("Control Panel")
        self.geometry("480x320")
        self.configure(bg="#1e1e1e")

        ttk.Label(self, text="Modules", font=XL_FONT).pack(pady=10)

        btn_frame = ttk.Frame(self)
        btn_frame.pack(expand=True, pady=10)

        ttk.Button(btn_frame, text="Heater", command=self.open_heater, **BTN_STYLE).grid(row=0, column=0, pady=10)
        ttk.Button(btn_frame, text="Steamer", command=self.open_steamer, **BTN_STYLE).grid(row=1, column=0, pady=10)
        ttk.Button(btn_frame, text="Convection", command=self.open_convection, **BTN_STYLE).grid(row=2, column=0, pady=10)

        ttk.Button(self, text="Back", command=self.destroy, **BTN_STYLE).pack(pady=(0, 15))

    def open_heater(self):
        HeaterWindow(self)

    def open_steamer(self):
        SteamerWindow(self)

    def open_convection(self):
        FanWindow(self)

class HeaterWindow(tk.Toplevel):
    def __init__(self, master):
        super().__init__(master)
        self.title("Heater Control")
        self.geometry("480x320")
        self.configure(bg="#1e1e1e")

        ttk.Label(self, text="Target Temperature (°C)", font=LARGE_FONT).pack(pady=(20, 10))
        self.temp_entry = ttk.Entry(self, font=LARGE_FONT, width=10)
        self.temp_entry.pack()

        ttk.Button(self, text="Apply", command=self.apply_temp, **BTN_STYLE).pack(pady=10)
        ttk.Button(self, text="Back", command=self.destroy, **BTN_STYLE).pack(pady=5)

    def apply_temp(self):
        temp_val = self.temp_entry.get()
        messagebox.showinfo("Heater", f"Target heater temp set to {temp_val} °C")

class SteamerWindow(tk.Toplevel):
    def __init__(self, master):
        super().__init__(master)
        self.title("Steamer Control")
        self.geometry("480x320")
        self.configure(bg="#1e1e1e")

        ttk.Label(self, text="Timer ON (sec)", font=LARGE_FONT).pack(pady=10)
        self.on_entry = ttk.Entry(self, font=LARGE_FONT, width=10)
        self.on_entry.pack()

        ttk.Label(self, text="Delay (sec)", font=LARGE_FONT).pack(pady=10)
        self.delay_entry = ttk.Entry(self, font=LARGE_FONT, width=10)
        self.delay_entry.pack()

        btn_frame = ttk.Frame(self)
        btn_frame.pack(pady=10)

        ttk.Button(btn_frame, text="Apply", command=self.apply_steam, **BTN_STYLE).grid(row=0, column=0, padx=10)
        ttk.Button(btn_frame, text="Stop", command=self.stop_steam, **BTN_STYLE).grid(row=0, column=1, padx=10)

        ttk.Button(self, text="Back", command=self.destroy, **BTN_STYLE).pack(pady=5)

    def apply_steam(self):
        on_time = self.on_entry.get()
        delay = self.delay_entry.get()
        messagebox.showinfo("Steamer", f"Steamer on for {on_time}s after {delay}s delay")

    def stop_steam(self):
        messagebox.showinfo("Steamer", "Steamer stopped")

class FanWindow(tk.Toplevel):
    def __init__(self, master):
        super().__init__(master)
        self.title("Convection Control")
        self.geometry("480x320")
        self.configure(bg="#1e1e1e")

        self.fan_state = tk.BooleanVar(value=False)
        ttk.Label(self, text="Toggle Fan", font=LARGE_FONT).pack(pady=20)
        ttk.Checkbutton(self, text="Fan ON", variable=self.fan_state, command=self.toggle_fan).pack(pady=10)

        ttk.Button(self, text="Back", command=self.destroy, **BTN_STYLE).pack(pady=10)

    def toggle_fan(self):
        state = self.fan_state.get()
        messagebox.showinfo("Fan", f"Fan turned {'ON' if state else 'OFF'}")

if __name__ == "__main__":
    app = SmokerApp()
    app.update_temps()
    app.mainloop()
