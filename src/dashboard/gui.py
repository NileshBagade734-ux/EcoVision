import tkinter as tk
from tkinter import filedialog
from PIL import Image, ImageTk
import cv2
from src.inference.predict import predict
import os
import csv
from datetime import datetime


# ---------------- Logging Setup ----------------
LOG_FILE = os.path.join(os.path.dirname(__file__), "../../logs/gui_predictions.csv")
os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)

if not os.path.exists(LOG_FILE):
    with open(LOG_FILE, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["timestamp", "image", "label", "confidence", "entropy", "route"])

CAPTURE_DIR = os.path.join(os.path.dirname(__file__), "../../captured")
os.makedirs(CAPTURE_DIR, exist_ok=True)


class EcoSightGUI:
    def __init__(self, master):
        self.master = master
        master.title("EcoSight – AI Waste Segregation System")
        master.geometry("1100x800")
        master.configure(bg="#eef2f7")

        self.last_label = None
        self.last_confidence = 0

        # ---------------- Header ----------------
        self.header = tk.Label(
            master,
            text="EcoSight – Confidence Aware Waste Segregation",
            font=("Helvetica", 22, "bold"),
            bg="#1f2937",
            fg="white",
            pady=15
        )
        self.header.pack(fill="x")

        # ---------------- Main Frame ----------------
        self.main_frame = tk.Frame(master, bg="#eef2f7")
        self.main_frame.pack(pady=20)

        # Image Card
        self.image_card = tk.Frame(self.main_frame, bg="white", bd=2, relief="ridge")
        self.image_card.grid(row=0, column=0, padx=30)

        self.img_label = tk.Label(self.image_card, bg="white")
        self.img_label.pack(padx=20, pady=20)

        # Result Card
        self.result_card = tk.Frame(self.main_frame, bg="white", bd=2, relief="ridge")
        self.result_card.grid(row=0, column=1, padx=30)

        self.result_label = tk.Label(
            self.result_card,
            text="Prediction will appear here",
            font=("Helvetica", 14),
            bg="white",
            justify="left"
        )
        self.result_label.pack(padx=20, pady=40)

        # ---------------- Buttons ----------------
        self.button_frame = tk.Frame(master, bg="#eef2f7")
        self.button_frame.pack(pady=15)

        self.upload_btn = tk.Button(
            self.button_frame,
            text="📂 Upload Image",
            command=self.upload_image,
            bg="#10b981",
            fg="white",
            font=("Helvetica", 14, "bold"),
            width=18
        )
        self.upload_btn.grid(row=0, column=0, padx=15)

        self.capture_btn = tk.Button(
            self.button_frame,
            text="📸 Capture from Camera",
            command=self.capture_image,
            bg="#3b82f6",
            fg="white",
            font=("Helvetica", 14, "bold"),
            width=20
        )
        self.capture_btn.grid(row=0, column=1, padx=15)

        self.route_btn = tk.Button(
            self.button_frame,
            text="🧭 View Route (3D)",
            command=self.open_route_window,
            bg="#111827",
            fg="white",
            font=("Helvetica", 14, "bold"),
            width=18
        )
        self.route_btn.grid(row=0, column=2, padx=15)

        # ---------------- 2D Smart Bin Simulation ----------------
        self.sim_canvas = tk.Canvas(
            master,
            width=900,
            height=200,
            bg="#1f2937",
            highlightthickness=0
        )
        self.sim_canvas.pack(pady=20)

        self.create_bins()

    # ---------------- Create 2D Bins ----------------
    def create_bins(self):
        self.bins = {}
        labels = ["paper", "plastic", "glass", "metal", "cardboard"]

        colors = {
            "paper": "#3b82f6",
            "plastic": "#f59e0b",
            "glass": "#10b981",
            "metal": "#6b7280",
            "cardboard": "#8b5cf6"
        }

        start_x = 80

        for label in labels:
            body = self.sim_canvas.create_rectangle(
                start_x, 80,
                start_x + 130, 170,
                fill=colors[label],
                outline=""
            )

            lid = self.sim_canvas.create_rectangle(
                start_x, 70,
                start_x + 130, 80,
                fill="black",
                outline=""
            )

            self.sim_canvas.create_text(
                start_x + 65,
                185,
                text=label.upper(),
                fill="white",
                font=("Helvetica", 9, "bold")
            )

            self.bins[label] = {"lid": lid, "x": start_x}
            start_x += 160

    # ---------------- Upload ----------------
    def upload_image(self):
        file_path = filedialog.askopenfilename(
            filetypes=[("Image files", "*.jpg *.jpeg *.png")]
        )
        if file_path:
            self.process_image(file_path)

    # ---------------- Capture ----------------
    def capture_image(self):
        cap = cv2.VideoCapture(0)
        ret, frame = cap.read()
        cap.release()

        if ret:
            temp_path = os.path.join(CAPTURE_DIR, "temp_capture.jpg")
            cv2.imwrite(temp_path, frame)
            self.process_image(temp_path)

    # ---------------- Process Image ----------------
    def process_image(self, file_path):
        cv_img = cv2.imread(file_path)
        cv_img = cv2.cvtColor(cv_img, cv2.COLOR_BGR2RGB)

        img = Image.fromarray(cv_img)
        img = img.resize((400, 400))
        imgtk = ImageTk.PhotoImage(image=img)

        self.img_label.configure(image=imgtk)
        self.img_label.image = imgtk

        result = predict(file_path)

        self.last_label = result['label']
        self.last_confidence = result['confidence']

        text = (
            f"Label: {result['label']}\n"
            f"Confidence: {result['confidence']:.3f}\n"
            f"Entropy: {result['entropy']:.3f}\n"
            f"Route: {result['route']}"
        )

        self.result_label.config(text=text)

        self.route_animation(result['label'])

        # Auto open 3D route
        self.open_route_window()

        # Logging
        with open(LOG_FILE, "a", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([
                datetime.now(),
                os.path.basename(file_path),
                result['label'],
                result['confidence'],
                result['entropy'],
                result['route']
            ])

    # ---------------- 2D Animation ----------------
    def route_animation(self, label):
        if label not in self.bins:
            return

        self.sim_canvas.delete("waste")
        bin_data = self.bins[label]

        self.sim_canvas.move(bin_data["lid"], 0, -12)

        waste = self.sim_canvas.create_oval(
            450, 20, 490, 60,
            fill="white",
            outline="",
            tags="waste"
        )

        def drop():
            x1, y1, x2, y2 = self.sim_canvas.coords(waste)
            if y1 < 140:
                self.sim_canvas.move(waste, 0, 5)
                self.master.after(15, drop)
            else:
                self.sim_canvas.delete(waste)
                self.sim_canvas.move(bin_data["lid"], 0, 12)

        drop()

    # ---------------- 3D ROUTE WINDOW ----------------
    def open_route_window(self):
        if not self.last_label:
            return

        route_window = tk.Toplevel(self.master)
        route_window.title("3D Smart Bin Route Simulation")
        route_window.geometry("1100x650")
        route_window.configure(bg="#0f172a")

        tk.Label(
            route_window,
            text="Smart Routing Simulation",
            font=("Helvetica", 20, "bold"),
            bg="#0f172a",
            fg="white"
        ).pack(pady=10)

        # Confidence Bar
        confidence_canvas = tk.Canvas(
            route_window,
            width=400,
            height=20,
            bg="#1e293b",
            highlightthickness=0
        )
        confidence_canvas.pack(pady=10)

        confidence_canvas.create_rectangle(
            0, 0,
            400 * self.last_confidence, 20,
            fill="#22c55e",
            outline=""
        )

        canvas = tk.Canvas(
            route_window,
            width=1000,
            height=450,
            bg="#0f172a",
            highlightthickness=0
        )
        canvas.pack()

        labels = ["paper", "plastic", "glass", "metal", "cardboard"]

        colors = {
            "paper": "#3b82f6",
            "plastic": "#f59e0b",
            "glass": "#10b981",
            "metal": "#6b7280",
            "cardboard": "#8b5cf6"
        }

        bins = {}
        start_x = 120

        for label in labels:
            glow = "#facc15" if label == self.last_label else ""

            canvas.create_rectangle(
                start_x, 220,
                start_x + 140, 380,
                fill=colors[label],
                outline=glow,
                width=4 if label == self.last_label else 1
            )

            canvas.create_text(
                start_x + 70,
                400,
                text=label.upper(),
                fill="white",
                font=("Helvetica", 11, "bold")
            )

            bins[label] = start_x
            start_x += 180

        waste = canvas.create_oval(
            520, 50, 560, 90,
            fill="white",
            outline=""
        )

        target_x = bins[self.last_label] + 70

        def animate():
            x1, y1, x2, y2 = canvas.coords(waste)
            current_x = (x1 + x2) / 2

            if y1 < 320:
                dx = (target_x - current_x) / 8
                canvas.move(waste, dx, 6)
                route_window.after(15, animate)
            else:
                canvas.delete(waste)

        animate()


if __name__ == "__main__":
    root = tk.Tk()
    app = EcoSightGUI(root)
    root.mainloop()