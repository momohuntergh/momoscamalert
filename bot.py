# === VIP MoMoScamAlert – FULL X SCRAPER ===
import requests
from bs4 import BeautifulSoup
import re
import smtplib
import json
import time
import random
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv
import os

load_dotenv()

GMAIL_USER = os.getenv('GMAIL_USER')
GMAIL_APP_PASS = os.getenv('GMAIL_APP_PASS')

# === REAL X SCRAPER ===
def scrape_x(query, max_tweets=10):
    url = f"https://x.com/search?q={query}&src=typed_query&f=live"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    try:
        response = requests.get(url, headers=headers, timeout=10)
        soup = BeautifulSoup(response.text, 'html.parser')
        tweets = []
        for tweet in soup.find_all('div', {'data-testid': 'tweet'}):
            text_elem = tweet.find('div', {'data-testid': 'tweetText'})
            user_elem = tweet.find('a', {'role': 'link', 'href': re.compile(r'^/[^/]+/status')})
            if text_elem and user_elem:
                text = text_elem.get_text()
                user = user_elem['href'].split('/')[1]
                link = f"https://x.com{user_elem['href']}"
                tweets.append({'text': text, 'user': user, 'link': link})
                if len(tweets) >= max_tweets:
                    break
        return tweets
    except:
        return []

CHECK_INTERVAL = 600  # 10 mins (VIP speed)

# === EXTRACT PHONE ===
def extract_phone(text):
    pattern = r'\b(02[0-9]|05[0-9]|024|025|026|027|028|059|055|056)\d{7}\b'
    return re.findall(pattern, text)

# === DETECT LOCATION ===
def detect_location(text):
    locations = {
        'Kasoa': ['kasoa', 'awutu', 'cp'], 'Accra': ['accra', 'legon', 'madina', 'lapaz', 'osu'],
        'Kumasi': ['kumasi', 'adum', 'bantama'], 'Tema': ['tema', 'ashaiman'],
        'Takoradi': ['takoradi', 'sekondi'], 'Tamale': ['tamale'], 'Cape Coast': ['cape coast'],
        'Ho': ['ho'], 'Sunyani': ['sunyani']
    }
    text_lower = text.lower()
    for city, keywords in locations.items():
        if any(k in text_lower for k in keywords):
            return city
    return "Unknown"

# === EMAIL + WHATSAPP ALERT ===
def send_alert(scams):
    # EMAIL
    try:
        msg = MIMEMultipart()
        msg['From'] = GMAIL_USER
        msg['To'] = GMAIL_USER
        msg['Subject'] = f'VIP ALERT: {len(scams)} NEW SCAMS'
        body = "NEW SCAMS:\n\n"
        for s in scams:
            body += f"{s['phone']} | {s['location']} | @{s['user']}\n{s['link']}\n\n"
        msg.attach(MIMEText(body, 'plain'))
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(GMAIL_USER, GMAIL_APP_PASS)
        server.sendmail(GMAIL_USER, GMAIL_USER, msg.as_string())
        server.quit()
    except: pass

    # WHATSAPP (via Twilio – set in .env)
    try:
        from twilio.rest import Client
        client = Client(os.getenv('TWILIO_SID'), os.getenv('TWILIO_TOKEN'))
        for s in scams:
            client.messages.create(
                body=f"NEW SCAM: {s['phone']} in {s['location']}\n@{s['user']}\n{s['link']}",
                from_=os.getenv('TWILIO_FROM'),
                to=os.getenv('YOUR_PHONE')
            )
    except: pass

# === MAIN LOOP ===
print("VIP MODE: FULL X SCRAPER LIVE")

seen_phones = set()
if os.path.exists('seen.txt'):
    with open('seen.txt', 'r') as f:
        seen_phones = set(f.read().splitlines())

while True:
    try:
        print("Scraping X for REAL user scams...")
        new_scams = []
        queries = ['momo fraud', 'momo scam', 'mtn scam', 'mtm scammer', 'mobile money fraud', 'momo scammer number', 'momo fraudster']
        
        for query in queries:
            tweets = scrape_x(query, 5)
            for tweet in tweets:
                phones = extract_phone(tweet['text'])
                if phones and phones[0] not in seen_phones:
                    location = detect_location(tweet['text'])
                    scam = {
                        'phone': phones[0],
                        'text': tweet['text'],
                        'user': tweet['user'],
                        'location': location,
                        'link': tweet['link'],
                        'time': time.strftime("%Y-%m-%d %H:%M")
                    }
                    new_scams.append(scam)
                    seen_phones.add(phones[0])
                    with open('scams.json', 'a') as f:
                        f.write(json.dumps(scam) + '\n')
                    with open('seen.txt', 'a') as f:
                        f.write(phones[0] + '\n')
            time.sleep(3)

        if new_scams:
            print(f"VIP ALERT: {len(new_scams)} NEW SCAMS!")
            send_alert(new_scams)
        else:
            print("No new scams.")

        print(f"Sleeping {CHECK_INTERVAL//60} mins...")
        time.sleep(CHECK_INTERVAL)

    except KeyboardInterrupt:
        break
    except Exception as e:
        print(f"Error: {e}")
        time.sleep(60)
