import os
import shutil
import sqlite3
import time
import requests
import tempfile
import xml.etree.ElementTree as ET

BOT_TOKEN = ""
CHAT_ID = ""
KEYWORD = "gemstone crab hp threshold reached"
DB_PATH = os.path.expandvars(r'%LocalAppData%\Microsoft\Windows\Notifications\wpndatabase.db')
DB_COPY = os.path.join(tempfile.gettempdir(), 'wpndatabase_copy.db')

sent_notifications = set()

def send_telegram_message(text):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {"chat_id": CHAT_ID, "text": text}
    response = requests.post(url, data=payload)
    if response.status_code == 200:
        print("Telegram message sent:", text)
    else:
        print("Failed to send message:", response.text)

def extract_text_from_payload(blob):
    try:
        decoded = blob.decode('utf-8', errors='ignore')
        root = ET.fromstring(decoded)
        texts = [elem.text for elem in root.iter('text') if elem.text]
        return " ".join(texts).lower()
    except Exception as e:
        print(f"Failed to parse payload: {e}")
        return ""

def check_notifications():
    try:
        shutil.copy2(DB_PATH, DB_COPY)
    except Exception as e:
        print(f"Failed to copy DB: {e}")
        return

    try:
        conn = sqlite3.connect(DB_COPY)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT Id, Payload FROM Notification
            ORDER BY Id DESC LIMIT 20
        """)

        rows = cursor.fetchall()
        for notif_id, payload_blob in rows:
            if notif_id in sent_notifications:
                continue

            if not payload_blob:
                continue

            text = extract_text_from_payload(payload_blob)
            if KEYWORD in text:
                send_telegram_message(f"RuneLite Alert: Gemstone Crab is low HP!")
                sent_notifications.add(notif_id)

        conn.close()
    except Exception as e:
        print(f"Failed to read DB: {e}")

CRAB_RIGHT = [
    r"   (\_/)",
    r"   ( •_•)",
    r"   / >🦀"
]

def mirror_line(line):
    trans = str.maketrans(r'()/\<>' , r')(\/><')
    return line.translate(trans)[::-1]

CRAB_LEFT = [mirror_line(line) for line in CRAB_RIGHT]

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

# Global state for crab animation
position = 10
direction = 1
LEFT_BOUND = 10
RIGHT_BOUND = 50

def walking_crab(duration=1, interval=0.2, alerts_sent=0, last_checked=None, status_msg="Detecting crabs... 🦀"):
    global position, direction
    crab_width = max(len(line) for line in CRAB_RIGHT)
    start_time = time.time()
    while time.time() - start_time < duration:
        clear_screen()
        print('\n' * 3)

        crab = CRAB_RIGHT if direction == 1 else CRAB_LEFT
        padding = ' ' * position
        for line in crab:
            print(padding + line)

        position += direction

        if position >= RIGHT_BOUND:
            direction = -1
        elif position <= LEFT_BOUND:
            direction = 1

        print('\n🐚 RuneLite Gemstone Crab Alert Watcher v1.0')
        print(f"⏰ Last checked: {last_checked if last_checked else 'Never'}")
        print(f"📢 Alerts sent: {alerts_sent}")
        print(f"🔍 Status: {status_msg}")

        time.sleep(interval)

def main():
    global sent_notifications
    print("🐚 RuneLite Gemstone Crab Alert Watcher v1.0")
    print("🔍 Loaded successfully. Detecting crabs...")

    try:
        while True:
            check_notifications()
            now = time.strftime("%H:%M:%S")
            alerts_count = len(sent_notifications)
            status_msg = "Watching for dead crabs 🦀"

            # Run animation for 1 second, then loop
            walking_crab(duration=1,
                         alerts_sent=alerts_count,
                         last_checked=now,
                         status_msg=status_msg)

    except KeyboardInterrupt:
        print("\n👋 Exiting watcher. Goodbye!")

if __name__ == "__main__":
    main()
