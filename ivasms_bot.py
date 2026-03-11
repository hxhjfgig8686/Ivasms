import requests
import time
import re
from datetime import datetime
from bs4 import BeautifulSoup
from telegram import Bot
import phonenumbers

# ======================
# Telegram
# ======================

TOKEN = "8339174153:AAGbC5O4h66D_Mu6-fghTGThSgGtn4iXjDI"
CHAT_ID = "-1003745034804"

bot = Bot(token=TOKEN)

# ======================
# iVASMS
# ======================

URL = "https://www.ivasms.com/portal/live/my_sms"

cookies = {
    "session": "eyJpdiI6Ik1RSW9mbHJEcEZvM1dsUktBalFDUWc9PSIsInZhbHVlIjoiVEJKZ2F0b3orNS94bGZmN3lZbmxJRDJOb2FtNjIrSWdQdTdoTHdRVUxCMGlpaGZoSzAwZ3dQRXJJelBER0x1QzBwS2VUUTdsR0hvdTRBamVQeG96Y1oveG8yS1Yrc05kNjFIWVdDdkNpWHg4R3dFb056S1ViTERBN2FrbHBsR2kiLCJtYWMiOiIyZmRlNGU3ZjU5OTNhZDFkMTI1NjEyZjExYzlhZGEyNmVhNjNjOTc1YThlODgzOGQ3NjhkNDViYmUwMjI0NjM5IiwidGFnIjoiIn0%3D",
    "cf_clearance": "_fbp=fb.1.1771360375347.952287327218288030; cf_clearance=3CcSozPZ1LFQiFqNQKZmtLcJUPUwWXSh7N1eEvOCkVU-1772685350-1.2.1.1-hhjgvbY5QeJ64sLKHgkg1NIOw3_MbIG8BfXM8aBhsTCpr4QT6t80SzqCGxf6LA63okRvVyQrEAEoHqYfFjdC0l4CsbhBBEpyyOGxCCBQDEvnXW36kGBF1mqDawvzoOLyakaZJjnMMT3oOmiX24P7wDaE_.GguSbNFB9Fc8X2J5ALUAMMiVk1GJR_SDATvu8.M0mNlSXBBxJqNet5s_ep6U5wal9O9g_0kAb.Jc4Phxs; XSRF-TOKEN=eyJpdiI6InRQcG82SUUxV01jZVpQdVNWVVFlREE9PSIsInZhbHVlIjoiSGgwR2N3RkptV3JJakdGZkd5MEQzd1ZVS1h1OGs2UTJkUTY2NnU2c29PZGx3MXM1USsweDNyTVNMYm1tQkpnMi9xdXFrTXowQjQyNHlmMk5vcHlsUXB4aUlwTmFLb2RhTlZLelJzenVabC95Tk9oZ1RyaGwvak83dFZQTnhicGIiLCJtYWMiOiJkYjc4NzVhNzUwNWMyMDE1MzEzMjcxYjNiNjU3NGU4OTM3YTQ5ODdiYTFjODEzYTI3OGUxYzJhMDUyNTFlZjgwIiwidGFnIjoiIn0%3D; ivas_sms_session=eyJpdiI6Ik1RSW9mbHJEcEZvM1dsUktBalFDUWc9PSIsInZhbHVlIjoiVEJKZ2F0b3orNS94bGZmN3lZbmxJRDJOb2FtNjIrSWdQdTdoTHdRVUxCMGlpaGZoSzAwZ3dQRXJJelBER0x1QzBwS2VUUTdsR0hvdTRBamVQeG96Y1oveG8yS1Yrc05kNjFIWVdDdkNpWHg4R3dFb056S1ViTERBN2FrbHBsR2kiLCJtYWMiOiIyZmRlNGU3ZjU5OTNhZDFkMTI1NjEyZjExYzlhZGEyNmVhNjNjOTc1YThlODgzOGQ3NjhkNDViYmUwMjI0NjM5IiwidGFnIjoiIn0%3D"
}

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
    "Accept": "text/html"
}

# ======================
# Country detector
# ======================

def get_country(number):

    try:
        parsed = phonenumbers.parse(number)
        country = phonenumbers.region_code_for_number(parsed)

        if not country:
            return "🌍 Unknown"

        flag = "".join(chr(127397 + ord(c)) for c in country)
        return f"{flag} {country}"

    except Exception:
        return "🌍 Unknown"

# ======================
# Fetch page
# ======================

def fetch_sms():

    r = requests.get(URL, cookies=cookies, headers=headers)

    if r.status_code != 200:
        print("Request failed:", r.status_code)
        return None

    return r.text

# ======================
# Parse messages
# ======================

def parse_sms(html):

    soup = BeautifulSoup(html, "html.parser")

    messages = []

    rows = soup.find_all("tr")

    for row in rows:

        text = row.get_text(" ", strip=True)

        number_match = re.search(r"\+\d{8,15}", text)
        otp_match = re.search(r"\b\d{4,8}\b", text)

        if number_match and otp_match:

            number = number_match.group()
            otp = otp_match.group()

            messages.append({
                "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "number": number,
                "otp": otp,
                "msg": text
            })

    return messages

# ======================
# Send to Telegram
# ======================

def send_telegram(msg):

    country = get_country(msg["number"])

    text = f"""
✨ <b>OTP Received</b>

🕒 Time: {msg['time']}
📞 Number: {msg['number']}
🌍 Country: {country}
🔐 OTP: {msg['otp']}

📝 Message:
{msg['msg']}
"""

    bot.send_message(
        chat_id=CHAT_ID,
        text=text,
        parse_mode="HTML"
    )

# ======================
# Main loop
# ======================

def main():

    sent = set()

    while True:

        html = fetch_sms()

        if not html:
            time.sleep(10)
            continue

        messages = parse_sms(html)

        for msg in messages:

            if msg["otp"] not in sent:

                send_telegram(msg)
                sent.add(msg["otp"])

        time.sleep(10)


if __name__ == "__main__":
    main()