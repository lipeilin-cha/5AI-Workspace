# -*- coding: utf-8 -*-
import os, sys

GOV = r"C:\WinClaw_Vault\_governance"
TARGET_HASH = "9bfe2b6bbbd5e544910a920f714bc34660d36c8c"

found = None
with os.scandir(GOV) as it:
    for e in it:
        if e.is_file():
            import hashlib
            h = hashlib.md5()
            with open(e.path, "rb") as f:
                h.update(f.read())
            if h.hexdigest() == TARGET_HASH:
                found = e.name
                break

if not found:
    print("NOT FOUND")
    sys.exit(1)

print("FOUND BYTES:", repr(found.encode("utf-8")))
print("FOUND STR:", found)

old = os.path.join(GOV, found)
new = os.path.join(GOV, "� 治理中枢 MOC.md")  # emoji may be truncated

# Try rename
try:
    os.rename(old, new)
    print("RENAME DONE")
except Exception as ex:
    print(f"RENAME FAILED: {ex}")
    # Fallback: try with the git-tracked name
    new2 = os.path.join(GOV, "📜 治理中枢 MOC.md")
    if new2 != new:
        try:
            os.rename(old, new2)
            print("RENAME WITH EMOJI DONE")
        except Exception as ex2:
            print(f"RENAME WITH EMO ALSO FAILED: {ex2}")
