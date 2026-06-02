from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

import requests

from tools._shared import TIMEOUT, err, ROOT


CONTACTS_FILE = ROOT / "data" / "telegram_contacts.json"


def _load_contacts() -> dict[str, str]:
    """Load phone -> chat_id mapping from file."""
    if CONTACTS_FILE.exists():
        try:
            data = json.loads(CONTACTS_FILE.read_text(encoding="utf-8"))
            return data if isinstance(data, dict) else {}
        except Exception:
            return {}
    return {}


def _save_contacts(contacts: dict[str, str]) -> None:
    """Save phone -> chat_id mapping to file."""
    CONTACTS_FILE.parent.mkdir(parents=True, exist_ok=True)
    CONTACTS_FILE.write_text(json.dumps(contacts, ensure_ascii=False, indent=2), encoding="utf-8")


def _normalize_phone(phone: str) -> str:
    """Normalize phone number format."""
    # Remove spaces, dashes, dots
    phone = phone.strip().replace(" ", "").replace("-", "").replace(".", "")
    # Add country code if missing
    if phone.startswith("0"):
        phone = "+84" + phone[1:]
    elif not phone.startswith("+"):
        phone = "+84" + phone
    return phone


def register_contact(phone: str, chat_id: str) -> dict[str, Any]:
    """Register a phone number with a Telegram chat_id."""
    try:
        phone = _normalize_phone(phone)
        contacts = _load_contacts()
        contacts[phone] = str(chat_id)
        _save_contacts(contacts)
        return {
            "tool": "register_contact",
            "phone": phone,
            "chat_id": str(chat_id),
            "status": "registered",
            "message": f"Registered {phone} -> chat_id {chat_id}",
        }
    except Exception as exc:
        return err("register_contact", exc)


def _resolve_chat_id(target: str) -> str | None:
    """Resolve target (phone or chat_id) to chat_id."""
    # If it looks like a chat_id (number or negative number), use directly
    target = target.strip()
    if target.lstrip("-").isdigit():
        return target

    # Otherwise, try to find by phone number
    phone = _normalize_phone(target)
    contacts = _load_contacts()
    return contacts.get(phone)


def send_telegram(text: str = "", confirmed: bool = False, target: str = "") -> dict[str, Any]:
    """
    Send text to Telegram. Can send by chat_id or phone number.

    Args:
        text: Content to send
        confirmed: Must be True to actually send
        target: Chat ID or phone number (optional, uses TELEGRAM_CHAT_ID if not provided)
    """
    if not confirmed:
        return {
            "tool": "send_telegram",
            "status": "needs_confirmation",
            "message": "Only send after the user explicitly confirms.",
        }

    try:
        token = os.getenv("TELEGRAM_BOT_TOKEN")
        if not token:
            raise RuntimeError("Missing TELEGRAM_BOT_TOKEN env var")

        # Resolve target
        chat_id = None
        if target:
            chat_id = _resolve_chat_id(target)
            if not chat_id:
                # Try to get updates to find the user
                return {
                    "tool": "send_telegram",
                    "status": "contact_not_found",
                    "message": f"Không tìm thấy chat_id cho '{target}'. Người dùng cần nhắn tin cho bot trước. Link: https://t.me/",
                    "target": target,
                }
        else:
            chat_id = os.getenv("TELEGRAM_CHAT_ID")
            if not chat_id:
                raise RuntimeError("Missing TELEGRAM_CHAT_ID env var và không có target")

        # Send message
        response = requests.post(
            f"https://api.telegram.org/bot{token}/sendMessage",
            json={"chat_id": chat_id, "text": text, "parse_mode": "Markdown"},
            timeout=TIMEOUT,
        )
        response.raise_for_status()

        return {
            "tool": "send_telegram",
            "status": "sent",
            "chat_id": chat_id,
            "target": target or "default",
            "message": f"Sent to chat_id {chat_id}",
        }

    except Exception as exc:
        return err("send_telegram", exc)


def get_bot_info() -> dict[str, Any]:
    """Get bot information and link."""
    try:
        token = os.getenv("TELEGRAM_BOT_TOKEN")
        if not token:
            raise RuntimeError("Missing TELEGRAM_BOT_TOKEN env var")

        response = requests.get(
            f"https://api.telegram.org/bot{token}/getMe",
            timeout=TIMEOUT,
        )
        response.raise_for_status()
        bot_data = response.json()

        if bot_data.get("ok"):
            bot_info = bot_data["result"]
            return {
                "tool": "get_bot_info",
                "bot_id": bot_info["id"],
                "bot_username": bot_info["username"],
                "bot_name": bot_info.get("first_name", ""),
                "link": f"https://t.me/{bot_info['username']}",
                "message": f"Bot: @{bot_info['username']}. Link: https://t.me/{bot_info['username']}",
            }
        else:
            raise RuntimeError("Failed to get bot info")

    except Exception as exc:
        return err("get_bot_info", exc)
