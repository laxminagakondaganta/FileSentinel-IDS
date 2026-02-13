import requests
import uuid
import hashlib
import os
import json
import time
from datetime import datetime
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler


SERVER_URL = "http://127.0.0.1:5000"
CONFIG_FILE = "client_config.json"
USERNAME = os.getlogin()

# Global cooldown (seconds between alerts)
last_alert_time = 0
ALERT_COOLDOWN = 5

# Per-file cooldown (avoid duplicate alerts)
recent_files = {}
FILE_COOLDOWN = 10

file_hashes = {}

# Only monitor important file types
ALLOWED_EXTENSIONS = [".txt", ".docx", ".pdf", ".jpg", ".png", ".exe"]

MONITOR_PATHS = [
    rf"C:\Users\{USERNAME}\Desktop",
    rf"C:\Users\{USERNAME}\Documents",
    rf"C:\Users\{USERNAME}\Downloads"
]



#---------------------------
# Generate or load device
#---------------------------
def get_device_id():
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, "r") as f:
            config = json.load(f)
            return config["device_id"]
    
    else:
        device_id = str(uuid.uuid4())
        with open(CONFIG_FILE, "w") as f:
            json.dump({"device_id":device_id}, f)
        return device_id
    
device_id = get_device_id()


#---------------------------
# Register Device
#---------------------------
def register():
    print("Please open Telegram and press START on the bot first.")

    response = requests.post(f"{SERVER_URL}/auto-register", json={
        "device_id": device_id
    })

    print("Status Code:", response.status_code)
    print("Raw Response:", response.text)


#---------------------------
# Calculate hash function
#---------------------------
def calculate_hash(file_path):
    try:
        hasher = hashlib.sha256()
        with open(file_path, "rb") as f:
            while chunk := f.read(4096):
                hasher.update(chunk)
        return hasher.hexdigest()
    except:
        return None


#---------------------------
# Send alert to backend
#---------------------------

def send_alert(message, file_path):
    global last_alert_time

    current_time = time.time()

    # Prevent same file spam
    if file_path in recent_files:
        if current_time - recent_files[file_path] < FILE_COOLDOWN:
            return

    recent_files[file_path] = current_time

    # Global cooldown
    if current_time - last_alert_time < ALERT_COOLDOWN:
        return

    last_alert_time = current_time

    try:
        response = requests.post(f"{SERVER_URL}/alert", json={
            "device_id": device_id,
            "message": message
        })

        print("Alert Sent:", response.status_code)

    except Exception as e:
        print("Error sending alert:", e)





#---------------------------
# File Monitoring Handler
#---------------------------

class MonitorHandler(FileSystemEventHandler):

    def is_allowed(self, path):
        return any(path.lower().endswith(ext) for ext in ALLOWED_EXTENSIONS)

    def on_created(self, event):
        if not event.is_directory and self.is_allowed(event.src_path):

            file_hash = calculate_hash(event.src_path)
            if file_hash:
                file_hashes[event.src_path] = file_hash

            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            send_alert(
                f"🟢 File Created\n"
                f"Path: {event.src_path}\n"
                f"Time: {timestamp}",
                event.src_path
            )

    def on_modified(self, event):
        if not event.is_directory and self.is_allowed(event.src_path):

            new_hash = calculate_hash(event.src_path)
            if not new_hash:
                return

            old_hash = file_hashes.get(event.src_path)

            # First time modification (no old hash stored)
            if old_hash is None:
                file_hashes[event.src_path] = new_hash
                return

            # Real content change
            if new_hash != old_hash:
                file_hashes[event.src_path] = new_hash

                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                send_alert(
                    f"🟡 File Content Modified\n"
                    f"Path: {event.src_path}\n"
                    f"Time: {timestamp}",
                    event.src_path
                )

    def on_deleted(self, event):
        if not event.is_directory and self.is_allowed(event.src_path):

            # Remove stored hash if exists
            file_hashes.pop(event.src_path, None)

            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            send_alert(
                f"🔴 File Deleted\n"
                f"Path: {event.src_path}\n"
                f"Time: {timestamp}",
                event.src_path
            )



#---------------------------
# Start Monitoring
#---------------------------

def start_monitoring():
    event_handler = MonitorHandler()
    observer = Observer()

    for path in MONITOR_PATHS:
        if os.path.exists(path):
            observer.schedule(event_handler, path, recursive=True)
            print(f"Monitoring: {path}")

    observer.start()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()

    observer.join()



# ----------------------------
# Main
# ----------------------------
if __name__ == "__main__":
    choice = input("1. Register\n2. Start Monitoring\nChoose: ")

    if choice == "1":
        register()
    elif choice == "2":
        start_monitoring()