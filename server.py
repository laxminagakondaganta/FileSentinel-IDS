from flask import Flask, request, jsonify
import requests
from dotenv import load_dotenv
import os
import json

#------------------------------
# Load Environment Variables
#------------------------------

load_dotenv("tok.env")

BOT_TOKEN = os.getenv("BOT_TOKEN")

if not BOT_TOKEN:
    raise ValueError("Bot Token not found in .env")


#------------------------------
# Initialize Flask App   =    This creates your web server instance.,      Receive HTTP requests  , Respond to endpoints like /register and /alert
#------------------------------

app = Flask(__name__)


#------------------------------
# User Storage File
#------------------------------

USERS_FILE = "users.json"

# Create users.json file if not exists
if not os.path.exists(USERS_FILE):
    with open(USERS_FILE, "w") as f:
        json.dump({}, f)

def load_users():
    with open(USERS_FILE, "r") as f:
        return json.load(f)
    
def save_users(users):
    with open(USERS_FILE, "w") as f:
        json.dump(users, f, indent=4)


#------------------------------
# Health Check
#------------------------------

@app.route("/")
def home():
    return "Flask Telegram Backend Running✅"


#------------------------------
# Registering a device
#------------------------------

@app.route("/auto-register", methods=["POST"])
def auto_register():
    data = request.json
    device_id = data.get("device_id")

    if not device_id:
        return jsonify({"error": "Missing device_id"}), 400

    try:
        # Call Telegram getUpdates
        get_url = f"https://api.telegram.org/bot{BOT_TOKEN}/getUpdates"
        telegram_response = requests.get(get_url)

        if telegram_response.status_code != 200:
            return jsonify({
                "error": "Failed to contact Telegram API",
                "status_code": telegram_response.status_code
            }), 500

        response_data = telegram_response.json()

        if not response_data.get("result"):
            return jsonify({
                "error": "No Telegram interaction found. Please press START on the bot first."
            }), 400

        # Get latest user
        latest_update = response_data["result"][-1]
        chat_id = latest_update["message"]["chat"]["id"]

        # Save user
        users = load_users()
        users[device_id] = chat_id
        save_users(users)

        return jsonify({
            "message": "Auto registration successful",
            "chat_id": chat_id
        })

    except Exception as e:
        return jsonify({
            "error": "Auto registration failed",
            "details": str(e)
        }), 500




#------------------------------
# Send Alert
#------------------------------

@app.route("/alert", methods=["POST"])
def alert():
    data = request.json

    device_id = data.get("device_id")
    message = data.get("message")

    if not device_id or not message:
        return jsonify({"error":"Missing Device id or Message"}), 400

    users = load_users()

    if device_id not in users:
        return jsonify({"error":"Device not registered"}), 400
    
    chat_id = users[device_id]

    send_url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

    telegram_response = requests.post(send_url, data={
        "chat_id": chat_id,
        "text": message
    })

    return jsonify({
        "status": "Alert sent successfully",
        "telegram_response": telegram_response.json()
    })



#-------------------------------
# run server
#-------------------------------

if __name__ == "__main__":
    app.run(port=5000, debug=True, use_reloader=False)
