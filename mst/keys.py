"""Shortcuts as lists of virtual-key codes: optional Ctrl/Shift/Alt, then one key or mouse button."""
import ctypes

MODS = {0x11: "Ctrl", 0x10: "Shift", 0x12: "Alt"}
MOUSE = {0x04: "Mouse 3", 0x05: "Mouse 4", 0x06: "Mouse 5"}
SKIP = {0x01, 0x02, 0x03, 0x5B, 0x5C, *MODS, *range(0xA0, 0xA6)}  # left/right click, Win, duplicates

def down(vk):
    return bool(ctypes.windll.user32.GetAsyncKeyState(vk) & 0x8000)

def held(binding):
    return all(down(vk) for vk in binding)

def pressed(binding):
    """Like held, but Ctrl+F6 must not also count as F6."""
    return held(binding) and all(down(m) == (m in binding) for m in MODS)

def capture():
    for vk in range(0x04, 0xFF):
        if vk not in SKIP and down(vk):
            return [m for m in MODS if down(m)] + [vk]

def name(vk):
    if vk in MODS or vk in MOUSE:
        return MODS.get(vk) or MOUSE[vk]
    if 0x70 <= vk <= 0x87:
        return f"F{vk - 0x6F}"
    if 0x30 <= vk <= 0x5A:
        return chr(vk)
    user32 = ctypes.windll.user32
    extended = 1 << 24 if 0x21 <= vk <= 0x2E else 0
    text = ctypes.create_unicode_buffer(32)
    user32.GetKeyNameTextW((user32.MapVirtualKeyW(vk, 0) << 16) | extended, text, 32)
    return text.value or f"Key {vk}"

def label(binding):
    return " + ".join(name(vk) for vk in binding)
