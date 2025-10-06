#!/usr/bin/env python3
"""
Small helper script to list channels the account is in and show the last message from a given chat title or username.

Usage:
  python scripts/telegram_helpers.py --list
  python scripts/telegram_helpers.py --last "OTC Pro Trading Bot"

It uses TELEGRAM_API_ID, TELEGRAM_API_HASH and either TELEGRAM_SESSION_STRING or a file session named by TELEGRAM_SESSION_NAME from environment/.env.
"""
import os
import asyncio
import argparse
from telethon import TelegramClient, utils
from telethon.sessions import StringSession
from dotenv import load_dotenv

load_dotenv()

API_ID = os.getenv("TELEGRAM_API_ID")
API_HASH = os.getenv("TELEGRAM_API_HASH")
SESSION_STRING = os.getenv("TELEGRAM_SESSION_STRING")
SESSION_NAME = os.getenv("TELEGRAM_SESSION_NAME", "telegram_session")

if not API_ID or not API_HASH:
    raise SystemExit("Please set TELEGRAM_API_ID and TELEGRAM_API_HASH in environment or .env")

try:
    API_ID = int(API_ID)
except Exception:
    raise SystemExit("TELEGRAM_API_ID must be an integer")


def get_client():
    if SESSION_STRING:
        return TelegramClient(StringSession(SESSION_STRING), API_ID, API_HASH)
    return TelegramClient(SESSION_NAME, API_ID, API_HASH)


async def list_channels(client, limit=200):
    dialogs = await client.get_dialogs(limit=limit)
    channels = []
    for d in dialogs:
        ent = d.entity
        kind = None
        if getattr(ent, 'broadcast', False):
            kind = 'channel'
        elif getattr(ent, 'megagroup', False):
            kind = 'supergroup'
        elif hasattr(ent, 'title'):
            kind = 'group'
        else:
            kind = 'user'
        if kind in ('channel', 'supergroup', 'group'):
            channels.append({'id': ent.id, 'title': getattr(ent, 'title', None), 'username': getattr(ent, 'username', None), 'type': kind})
    return channels


async def last_message_for_title(client, title_or_username):
    dialogs = await client.get_dialogs(limit=500)
    target = None
    for d in dialogs:
        ent = d.entity
        title = getattr(ent, 'title', None)
        username = getattr(ent, 'username', None)
        if title and title.lower() == title_or_username.lower():
            target = ent
            break
        if username and username.lower().lstrip('@') == title_or_username.lower().lstrip('@'):
            target = ent
            break
    if not target:
        # fuzzy match by substring
        for d in dialogs:
            ent = d.entity
            title = getattr(ent, 'title', '') or ''
            username = getattr(ent, 'username', '') or ''
            if title_or_username.lower() in title.lower() or title_or_username.lower().lstrip('@') in username.lower():
                target = ent
                break
    if not target:
        return None, f"Chat titled/username '{title_or_username}' not found in dialogs."

    msgs = await client.get_messages(target, limit=1)
    if not msgs:
        return target, "No messages found in that chat."
    m = msgs[0]
    sender = 'Unknown'
    if m.sender:
        sender = getattr(m.sender, 'first_name', None) or getattr(m.sender, 'title', None) or 'Unknown'
        if getattr(m.sender, 'last_name', None):
            sender += ' ' + m.sender.last_name
    return target, f"ID: {m.id} | From: {sender} | Date: {m.date} | Message: {m.message or '[Media/No text]'}"


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--list', action='store_true', help='List channels/groups')
    parser.add_argument('--last', type=str, help='Get last message for chat title or username')
    args = parser.parse_args()

    client = get_client()
    await client.start()
    try:
        if args.list:
            channels = await list_channels(client)
            for c in channels:
                print(f"ID: {c['id']} | Title: {c['title']} | Username: {('@'+c['username']) if c['username'] else ''} | Type: {c['type']}")
        elif args.last:
            ent, res = await last_message_for_title(client, args.last)
            if ent:
                title = getattr(ent, 'title', None) or getattr(ent, 'username', None) or str(ent.id)
                print(f"Chat: {title} (ID: {ent.id})\n{res}")
            else:
                print(res)
        else:
            parser.print_help()
    finally:
        await client.disconnect()


if __name__ == '__main__':
    asyncio.run(main())
