# 🔐 IDS via Telegram (File Integrity Monitoring System)

A lightweight Python-based Intrusion Detection System (IDS) that monitors important user directories and sends real-time alerts to Telegram when files are:

- ✅ Created
- 🟡 Modified (content integrity verified using SHA256)
- 🔴 Deleted

---

## 🚀 Features

- Multi-user Telegram bot support
- Automatic device registration
- SHA256 file integrity verification
- Anti-spam alert protection
- Monitors:
  - Desktop
  - Documents
  - Downloads
- Cooldown & duplicate prevention
- Clean client-server architecture

---

## 🛠 Technologies Used

- Flask (Backend API)
- Watchdog (File system monitoring)
- Telegram Bot API
- Requests
- Python-dotenv
- SHA256 Hashing (File Integrity Monitoring)

---

## 📂 Project Structure

```
IDS-via-tele/
│
├── server.py
├── client.py
├── requirements.txt
├── tok.env
├── users.json
├── client_config.json
└── README.md
```

---

## ⚙️ Installation Guide

### 1️⃣ Clone the Repository

```
git clone <your-repo-url>
cd IDS-via-tele
```

### 2️⃣ Create Virtual Environment (Recommended)

```
python -m venv venv
venv\Scripts\activate
```

### 3️⃣ Install Dependencies

```
pip install -r requirements.txt
```

---

## 📦 requirements.txt

Make sure your `requirements.txt` contains:

```
Flask>=2.3
requests>=2.31
python-dotenv>=1.0
watchdog>=3.0
```

---

## 🤖 Telegram Bot Setup

1. Open Telegram
2. Search for **@BotFather**
3. Create a new bot:

```
/newbot
```

4. Copy the generated BOT TOKEN
5. Create a file named:

```
tok.env
```

6. Add the following inside `tok.env`:

```
BOT_TOKEN=YOUR_TELEGRAM_BOT_TOKEN
```

⚠ Do NOT add quotes around the token.

---

## 🖥 Running the Project

### 🔹 Step 1 — Start Backend Server

```
python server.py
```

Server runs on:

```
http://127.0.0.1:5000
```

---

### 🔹 Step 2 — Register Device

Open a new terminal:

```
python client.py
```

Choose:

```
1
```

Then open Telegram and press **START** on your bot.

---

### 🔹 Step 3 — Start Monitoring

Run:

```
python client.py
```

Choose:

```
2
```

The system will monitor:

- Desktop
- Documents
- Downloads

---

## 🔐 Integrity Monitoring Logic

When a file is modified:

1. SHA256 hash is calculated
2. Compared with previously stored hash
3. Alert is sent ONLY if actual content changes

This prevents false alerts caused by metadata changes.

---

## 🛡 Security & Stability Features

- Global cooldown to prevent spam
- Per-file cooldown protection
- File extension filtering
- System folder exclusion
- Automatic device-to-user mapping
- Exception-safe alert handling

---

## ⚠ Important Notes

Add this to `.gitignore`:

```
tok.env
users.json
client_config.json
__pycache__/
```

⚠ Never upload `tok.env` to GitHub.

Run terminal as Administrator if monitoring restricted folders.

---

## 🏆 Future Improvements

- Persistent hash storage
- Ransomware behavior detection
- Executable file monitoring
- Email alert integration
- Cloud deployment (Render/Heroku)
- Convert client to .exe
- Add severity levels

---

## 📜 License

This project is for educational and demonstration purposes.

---

## 👨‍💻 Author

Developed as a File Integrity Monitoring (FIM) system using Python & Telegram Bot API.

## Run

python server.py
python client.py