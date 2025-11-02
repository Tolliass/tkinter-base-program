import tkinter as tk
from tkinter import messagebox, simpledialog
from tkinter import ttk
import csv, os


class Main(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Simple Tkinter App")
        self.geometry("300x200")
        self.resizable(False, False)
        self.attributes("-fullscreen", True)

        # Layout: row 0 = screen area, row 1 = nav buttons
        self.rowconfigure(0, weight=100)
        self.rowconfigure(1, weight=1)
        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, weight=1)

        self.device_options = self._load_device_options("Devices.csv")

        # Frames
        self.frames = {
            "devices": DeviceConnectionsFrame(self, controller=self),
            "test": TestFrame(self, controller=self),
            "engineer": EngineerSettingsFrame(
                self, controller=self
            ),  # empty; password protected
        }

        # Cycle order excludes engineer
        self.frame_order = ["devices", "test"]
        self.current_frame_index = 0

        # Stack frames
        for frame in self.frames.values():
            frame.grid(row=0, column=0, columnspan=2, sticky="nsew")

        self.show_frame(self.frame_order[self.current_frame_index])

        # Root nav bar (3 direct-jump buttons)
        self.create_root_nav()

        # Keys: remove left/right cycling; keep ESC + F11
        self.bind("<Escape>", lambda e: self.destroy())
        self.bind("<F11>", lambda e: self.toggle_fullscreen())

    def create_root_nav(self):
        # Clear row=1 (if re-creating)
        for w in self.grid_slaves(row=1):
            w.destroy()

        bar = tk.Frame(self)
        bar.grid(row=1, column=0, columnspan=2, sticky="nsew", padx=10, pady=6)
        bar.columnconfigure(0, weight=1)
        bar.columnconfigure(1, weight=1)
        bar.columnconfigure(2, weight=1)

        tk.Button(
            bar,
            text="Devices",
            font=("helvetica", 28),
            command=lambda: self.show_frame("devices"),
        ).grid(row=0, column=0, sticky="nsew", padx=5)
        tk.Button(
            bar,
            text="Test",
            font=("helvetica", 28),
            command=lambda: self.show_frame("test"),
        ).grid(row=0, column=1, sticky="nsew", padx=5)
        tk.Button(
            bar,
            text="Engineer",
            font=("helvetica", 28),
            command=self.open_engineer_settings,
        ).grid(row=0, column=2, sticky="nsew", padx=5)

    def show_frame(self, name):
        # Update index if in cycle list
        if name in self.frame_order:
            self.current_frame_index = self.frame_order.index(name)

        frame = self.frames[name]
        if hasattr(frame, "on_show"):
            frame.on_show()
        frame.tkraise()

    def go_next(self):
        self.current_frame_index = (self.current_frame_index + 1) % len(
            self.frame_order
        )
        self.show_frame(self.frame_order[self.current_frame_index])

    def toggle_fullscreen(self):
        self.attributes("-fullscreen", not self.attributes("-fullscreen"))

    # Password gate for Engineer Settings
    def open_engineer_settings(self):
        pwd = simpledialog.askstring("Engineer Settings", "Enter password:", show="*")
        if pwd == "1234":  # change as needed
            self.show_frame("engineer")
        elif pwd is not None:
            messagebox.showerror("Access Denied", "Incorrect password.")

    def _load_device_options(self, csv_path: str):
        devices = {}
        if not os.path.exists(csv_path):
            return devices

        with open(csv_path, newline="", encoding="utf-8") as f:
            r = csv.reader(f)
            header = next(r, None)  # skip header
            for row in r:
                row = [c.strip() for c in row if c.strip() != ""]
                if len(row) >= 3:
                    name = row[0]
                    dev1 = float(row[1])
                    dev2 = float(row[2])
                    devices[name] = (dev1, dev2)
        return devices


# --------- Frames ---------


class DeviceConnectionsFrame(tk.Frame):
    def __init__(self, parent, controller: Main):
        super().__init__(parent, borderwidth=1, relief="ridge")
        self.controller = controller

        for r in range(6):
            self.rowconfigure(r, weight=0)
        self.rowconfigure(6, weight=1)
        self.columnconfigure(1, weight=1)
        self.create_widgets()

    def create_widgets(self):
        tk.Label(self, text="Device Connections", font=("Arial", 16)).grid(
            row=0, column=0, columnspan=2, pady=(10, 8)
        )

        tk.Label(self, text="Power Meter:").grid(
            row=1, column=0, sticky="e", padx=10, pady=6
        )
        self.power_meter_var = tk.StringVar()
        ttk.Combobox(
            self,
            textvariable=self.power_meter_var,
            state="readonly",
            values=["Select...", "USB-1", "USB-2", "COM3", "COM4"],
            width=20,
        ).grid(row=1, column=1, sticky="ew", padx=10, pady=6)

        tk.Label(self, text="Laser Driver:").grid(
            row=2, column=0, sticky="e", padx=10, pady=6
        )
        self.laser_driver_var = tk.StringVar()
        ttk.Combobox(
            self,
            textvariable=self.laser_driver_var,
            state="readonly",
            values=["Select...", "USB-1", "USB-2", "COM3", "COM4"],
            width=20,
        ).grid(row=2, column=1, sticky="ew", padx=10, pady=6)

        # Option combobox
        tk.Label(self, text="Option:").grid(
            row=3, column=0, sticky="e", padx=10, pady=6
        )
        self.option_var = tk.StringVar()

        values = ["Select..."] + list(self.controller.device_options.keys())
        self.option_combo = ttk.Combobox(
            self,
            textvariable=self.option_var,
            state="readonly",
            values=values,
            width=20,
        )
        self.option_combo.current(0)
        self.option_combo.grid(row=3, column=1, sticky="ew", padx=10, pady=6)

        # Bind change event
        self.option_combo.bind("<<ComboboxSelected>>", self.update_currents)

        # Labels for currents
        tk.Label(self, text="Device 1 Current:").grid(
            row=4, column=0, sticky="e", padx=10, pady=6
        )
        self.lbl_dev1_current = tk.Label(self, text="-")
        self.lbl_dev1_current.grid(row=4, column=1, sticky="w", padx=10, pady=6)

        tk.Label(self, text="Device 2 Current:").grid(
            row=5, column=0, sticky="e", padx=10, pady=6
        )
        self.lbl_dev2_current = tk.Label(self, text="-")
        self.lbl_dev2_current.grid(row=5, column=1, sticky="w", padx=10, pady=6)

    def update_currents(self, event=None):
        name = self.option_var.get()
        data = self.controller.device_options.get(name)

        if not data:
            self.lbl_dev1_current.config(text="-")
            self.lbl_dev2_current.config(text="-")
            return

        dev1, dev2 = data
        self.lbl_dev1_current.config(text=f"{dev1} mA")
        self.lbl_dev2_current.config(text=f"{dev2} mA")


class TestFrame(tk.Frame):
    def __init__(self, parent, controller: Main):
        super().__init__(parent, borderwidth=1, relief="ridge")
        self.controller = controller

        for r in range(10):
            self.rowconfigure(r, weight=0)
        self.rowconfigure(10, weight=1)
        self.columnconfigure(1, weight=1)
        self.create_widgets()

    def create_widgets(self):
        tk.Label(self, text="Test Screen", font=("Arial", 16)).grid(
            row=0, column=0, columnspan=2, pady=(10, 8)
        )

        tk.Button(
            self,
            text="Initial test",
            width=16,
            command=lambda: self.set_mode("Initial"),
        ).grid(row=1, column=0, padx=10, pady=6, sticky="w")
        tk.Button(
            self, text="Retest", width=16, command=lambda: self.set_mode("Retest")
        ).grid(row=1, column=1, padx=10, pady=6, sticky="e")

        tk.Label(self, text="Batch Number:").grid(
            row=2, column=0, sticky="e", padx=10, pady=6
        )
        tk.Label(self, text="Serial Number:").grid(
            row=3, column=0, sticky="e", padx=10, pady=6
        )

        self.batch_var = tk.StringVar()
        self.serial_var = tk.StringVar()
        self.mode = "Initial"

        tk.Entry(self, textvariable=self.batch_var).grid(
            row=2, column=1, sticky="ew", padx=10, pady=6
        )
        tk.Entry(self, textvariable=self.serial_var).grid(
            row=3, column=1, sticky="ew", padx=10, pady=6
        )

        # Test button
        tk.Button(self, text="Test", height=2, command=self.run_test).grid(
            row=8, column=0, columnspan=2, sticky="ew", padx=10, pady=(12, 6)
        )

        # Status
        self.status_var = tk.StringVar(value="Status: Idle")
        tk.Label(self, textvariable=self.status_var, anchor="w").grid(
            row=9, column=0, columnspan=2, sticky="ew", padx=10, pady=(0, 10)
        )

    def set_mode(self, mode):
        self.mode = mode
        self.status_var.set(f"Status: {mode} selected")

    def run_test(self):
        batch = self.batch_var.get().strip()
        serial = self.serial_var.get().strip()
        if not batch or not serial:
            messagebox.showwarning(
                "Missing Info", "Please enter both Batch Number and Serial Number."
            )
            return
        self.status_var.set(
            f"Status: Running {self.mode} test (Batch: {batch}, Serial: {serial})..."
        )
        # ... your test logic ...
        # self.status_var.set("Status: Test complete")


class EngineerSettingsFrame(tk.Frame):
    def __init__(self, parent, controller: Main):
        super().__init__(parent, borderwidth=1, relief="ridge")
        self.controller = controller
        tk.Label(self, text="Engineer Settings", font=("Arial", 16)).pack(pady=12)
        # Empty for now


if __name__ == "__main__":
    app = Main()
    app.mainloop()
