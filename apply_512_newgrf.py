#!/usr/bin/env python3
"""Guarded experimental local 512-NewGRF patch for the audited OpenTTD fork.
Does NOT extend the 8-bit multiplayer game-info GRF list.
"""
from pathlib import Path
import re


def replace_once(path, old, new):
    p = Path(path)
    if not p.is_file():
        raise SystemExit(f"Missing source file: {path}")
    text = p.read_text(encoding="utf-8")
    if text.count(old) != 1:
        raise SystemExit(f"Expected exactly one match in {path}: {old!r}; found {text.count(old)}")
    p.write_text(text.replace(old, new), encoding="utf-8")
    print(f"Patched {path}")


def replace_regex_once(path, pattern, replacement):
    p = Path(path)
    if not p.is_file():
        raise SystemExit(f"Missing source file: {path}")
    text = p.read_text(encoding="utf-8")
    result, count = re.subn(pattern, replacement, text)
    if count != 1:
        raise SystemExit(f"Expected one match in {path}, found {count}: {pattern}")
    p.write_text(result, encoding="utf-8")
    print(f"Patched {path}")


replace_regex_once('src/newgrf_config.h', r'(MAX_NON_STATIC_GRF_COUNT\s*=\s*)256\b', r'\g<1>512')
replace_once('src/newgrf_gui.cpp', 'count >= NETWORK_MAX_GRF_COUNT', 'count >= MAX_NON_STATIC_GRF_COUNT')
replace_once('src/settings.cpp', '++num_grfs > NETWORK_MAX_GRF_COUNT', '++num_grfs > MAX_NON_STATIC_GRF_COUNT')
# Guard against reaching beyond the maximum if this code is entered with an over-limit list.
replace_once('src/newgrf.cpp', 'num_non_static == MAX_NON_STATIC_GRF_COUNT', 'num_non_static >= MAX_NON_STATIC_GRF_COUNT')
print('Local limit raised to 512. Multiplayer network discovery remains capped at 255.')
