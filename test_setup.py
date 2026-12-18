#!/usr/bin/env python3
"""
Smoke test / health check for Game Vision Agent.

Run before a real session:
    python test_setup.py

Exit code 0 = all critical checks passed.
"""

from __future__ import annotations

import importlib
import os
import sys
from pathlib import Path

PASS = 0
FAIL = 0
WARN = 0


def ok(msg: str):
    global PASS
    PASS += 1
    print(f"  [PASS] {msg}")


def fail(msg: str):
    global FAIL
    FAIL += 1
    print(f"  [FAIL] {msg}")


def warn(msg: str):
    global WARN
    WARN += 1
    print(f"  [WARN] {msg}")


def section(title: str):
    print(f"\n=== {title} ===")


def check_python():
    section("Python")
    v = sys.version_info
    if v.major == 3 and v.minor >= 10:
        ok(f"Python {v.major}.{v.minor}.{v.micro}")
    elif v.major == 3 and v.minor >= 9:
        warn(f"Python {v.major}.{v.minor} works, but 3.10+ is preferred")
    else:
        fail(f"Python {v.major}.{v.minor} is too old (need 3.9+)")


def check_imports():
    section("Dependencies")
    modules = [
        "mss",
        "cv2",
        "numpy",
        "pyautogui",
        "pynput",
        "gradio",
        "dotenv",
        "requests",
        "PIL",
        "pygetwindow",
    ]
    for name in modules:
        try:
            importlib.import_module(name)
            ok(f"import {name}")
        except Exception as e:
            fail(f"import {name}: {e}")


def check_project_modules():
    section("Project modules")
    root = Path(__file__).resolve().parent
    if str(root) not in sys.path:
        sys.path.insert(0, str(root))

    for name in [
        "config",
        "capture",
        "brain",
        "actions",
        "dashboard",
        "profiles",
        "overlay",
        "usage",
        "recorder",
    ]:
        try:
            importlib.import_module(name)
            ok(f"import {name}")
        except Exception as e:
            fail(f"import {name}: {e}")


def check_env():
    section("Configuration (.env)")
    from config import (
        PROVIDER,
        API_KEY,
        MODEL,
        BASE_URL,
        WINDOW_TITLE_MATCH,
        PREFER_GAME_WINDOW,
        ADAPTIVE_MODE,
        DRY_RUN,
    )

    ok(f"PROVIDER = {PROVIDER}")
    ok(f"MODEL = {MODEL}")
    ok(f"BASE_URL = {BASE_URL}")
    ok(f"WINDOW_TITLE_MATCH = {WINDOW_TITLE_MATCH}")
    ok(f"PREFER_GAME_WINDOW = {PREFER_GAME_WINDOW}")
    ok(f"ADAPTIVE_MODE = {ADAPTIVE_MODE}")
    ok(f"DRY_RUN = {DRY_RUN}")

    if API_KEY and len(API_KEY) > 8 and "your_key" not in API_KEY.lower():
        ok("API key looks set")
    else:
        warn("API key missing or still placeholder — brain calls will fail until set")


def check_capture():
    section("Screen capture")
    try:
        from capture import capture_screen, resize_for_model, image_to_base64, find_game_window

        region = find_game_window()
        if region:
            ok(f"Found window: {region.get('title', '?')} ({region['width']}x{region['height']})")
        else:
            warn("No matching game window found (will fall back to full monitor)")

        frame, used = capture_screen()
        h, w = frame.shape[:2]
        ok(f"Captured frame {w}x{h} from '{used.get('title', 'monitor')}'")

        small, inv = resize_for_model(frame)
        sh, sw = small.shape[:2]
        ok(f"Resized for model → {sw}x{sh} (inv_scale={inv:.3f})")

        b64 = image_to_base64(small)
        if len(b64) > 100:
            ok(f"JPEG base64 length = {len(b64):,}")
        else:
            fail("base64 image suspiciously short")
    except Exception as e:
        fail(f"Capture failed: {e}")


def check_profiles():
    section("Profiles")
    try:
        from profiles import list_profile_names, get_profile, all_profiles

        names = list_profile_names()
        if not names:
            fail("No profiles loaded")
            return
        ok(f"{len(names)} profiles: {', '.join(names)}")
        for n in names:
            p = get_profile(n)
            if "default_instructions" not in p:
                fail(f"Profile {n} missing default_instructions")
            else:
                ok(f"Profile OK: {n}")
    except Exception as e:
        fail(f"Profiles failed: {e}")


def check_actions_dry():
    section("Actions module (no real input)")
    try:
        from actions import perform_action, release_all_keys

        # none / wait should be safe
        perform_action({"type": "none"})
        perform_action({"type": "wait", "seconds": 0.05})
        release_all_keys()
        ok("none / wait / release_all_keys executed")
    except Exception as e:
        fail(f"Actions failed: {e}")


def check_api_optional():
    section("API connectivity (optional)")
    from config import API_KEY, MODEL, BASE_URL, PROVIDER

    if not API_KEY or "your_key" in API_KEY.lower():
        warn("Skipped API test — no key configured")
        return

    try:
        import requests

        # Lightweight non-vision ping: list-less chat with tiny prompt
        # Some providers may reject; we only check HTTP reaches the host.
        headers = {
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json",
        }
        if PROVIDER == "openrouter":
            headers["HTTP-Referer"] = "https://github.com/999MadHatter/roblox-ai-agent"
            headers["X-Title"] = "Game Vision Agent Smoke Test"

        payload = {
            "model": MODEL,
            "messages": [{"role": "user", "content": "Reply with exactly: pong"}],
            "max_tokens": 8,
            "temperature": 0,
        }
        r = requests.post(
            f"{BASE_URL}/chat/completions",
            headers=headers,
            json=payload,
            timeout=30,
        )
        if r.status_code == 200:
            ok(f"API responded 200 ({PROVIDER} / {MODEL})")
            try:
                text = r.json()["choices"][0]["message"]["content"]
                ok(f"Model reply: {text!r}")
            except Exception:
                warn("200 OK but could not parse content")
        else:
            fail(f"API status {r.status_code}: {r.text[:200]}")
    except Exception as e:
        fail(f"API request failed: {e}")


def check_gpu_note():
    section("Hardware note")
    ok("No local GPU required — vision model runs remotely (API)")
    ok("Local machine only needs CPU for capture, UI, and input control")


def main():
    print("Game Vision Agent — setup smoke test")
    print(f"Working directory: {Path.cwd()}")

    check_python()
    check_imports()
    check_project_modules()
    check_env()
    check_profiles()
    check_capture()
    check_actions_dry()
    check_api_optional()
    check_gpu_note()

    print("\n=== Summary ===")
    print(f"  PASS: {PASS}")
    print(f"  WARN: {WARN}")
    print(f"  FAIL: {FAIL}")

    if FAIL:
        print("\nResult: BROKEN — fix FAIL items before running the agent.")
        sys.exit(1)
    if WARN:
        print("\nResult: OK with warnings — agent may run, but check WARNs.")
        sys.exit(0)
    print("\nResult: ALL GOOD — safe to run: python main.py")
    sys.exit(0)


if __name__ == "__main__":
    main()
