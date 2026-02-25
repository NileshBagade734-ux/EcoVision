# src/logging/logger.py
import csv
import os
from datetime import datetime

LOG_FILE = "logs/predictions.csv"

# Ensure the logs folder exists
os.makedirs("logs", exist_ok=True)

def log_prediction(filename, label, confidence, entropy, route):
    file_exists = os.path.isfile(LOG_FILE)
    with open(LOG_FILE, mode='a', newline='') as f:
        writer = csv.writer(f)
        if not file_exists:
            # Write header if file doesn't exist
            writer.writerow(["timestamp", "filename", "label", "confidence", "entropy", "route"])
        writer.writerow([
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            filename,
            label,
            confidence,
            float(entropy),
            route
        ])