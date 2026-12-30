import os
import json
import random
import asyncio
from zoneinfo import ZoneInfo
from telethon import TelegramClient
from telethon.errors import FloodWaitError
from telethon.tl.types import MessageMediaWebPage

API_ID = int(os.environ["TELEGRAM_API_ID"])
API_HASH = os.environ["TELEGRAM_API_HASH"]
ZIEL_KANAL = int(os.environ["ZIEL_KANAL_ID"])
TOPIC_RAW = os.environ.get("ZIEL_TOPIC_ID", "").strip()
ZIEL_TOPIC = int(TOPIC_RAW) if TOPIC_RAW else None

QUELLEN_RAW = os.environ.get("QUELL_IDS", "").strip()
QUELLEN = [int(x.strip()) for x in QUELLEN_RAW.split(",") if x.strip()]
STATE_FILE = "/app/data/backup_state.json"

def load_state():
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, "r") as f:
            return json.load(f)
    return {}

def save_state(state):
    with open(STATE_FILE, "w") as f:
        json.dump(state, f)

async def send_safe(coro_func, *args, **kwargs):
    while True:
        try:
            return await coro_func(*args, **kwargs)
        except FloodWaitError as e:
            wartezeit = e.seconds + 5
            print(f"Telegram Rate-Limit erreicht – pausiere automatisch {wartezeit} Sekunden...")
            await asyncio.sleep(wartezeit)

async def run_backup():
    client = TelegramClient("/app/data/backup_session", API_ID, API_HASH)
    await client.start()
    state = load_state()

    for quelle_id in QUELLEN:
        last_id = state.get(str(quelle_id), 0)
        chat = await client.get_entity(quelle_id)
        quelle_name = getattr(chat, "title", None) or f"{getattr(chat, 'first_name', '')} {getattr(chat, 'last_name', '')}".strip() or str(quelle_id)
        print(f"Starte Backup für '{quelle_name}' ab Beitrag-ID {last_id + 1}...")

        zaehler = 0
        async for msg in client.iter_messages(quelle_id, min_id=last_id, reverse=True):
            if not (msg.text or msg.media):
                continue

            sender = await msg.get_sender()
            if sender:
                verfasser = getattr(sender, "title", None) or f"{getattr(sender, 'first_name', '')} {getattr(sender, 'last_name', '')}".strip()
                if getattr(sender, "username", None):
                    verfasser += f" (@{sender.username})"
            else:
                verfasser = "Unbekannt"

            zeit = msg.date.astimezone(ZoneInfo("Europe/Berlin")).strftime("%d.%m.%Y %H:%M:%S")
            meta = f"🕒 `{zeit}` | 📌 **Quelle:** {quelle_name} | 👤 **Von:** {verfasser}"

            klon = None
            has_real_media = msg.media and not isinstance(msg.media, MessageMediaWebPage)

            if has_real_media:
                klon = await send_safe(client.send_file, ZIEL_KANAL, msg.media, caption=msg.text or "", reply_to=ZIEL_TOPIC)
            elif msg.text:
                klon = await send_safe(client.send_message, ZIEL_KANAL, msg.text, reply_to=ZIEL_TOPIC)

            if klon:
                await send_safe(client.send_message, ZIEL_KANAL, meta, reply_to=klon.id)

            state[str(quelle_id)] = msg.id
            save_state(state)
            zaehler += 1

            if zaehler % 50 == 0:
                print(f"{zaehler} Beiträge gesichert – 15s Schutzpause...")
                await asyncio.sleep(15)
            else:
                await asyncio.sleep(random.uniform(2.5, 4.5))

        print(f"Fertig mit '{quelle_name}' ({zaehler} Beiträge gesichert).")

    print("Komplettes Backup erfolgreich abgeschlossen!")
    await client.disconnect()

asyncio.run(run_backup())
