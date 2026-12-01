"""Turn the Gradle build output into a Mihon extension repo (legacy index.min.json format).

Usage: publish.py <source checkout> <repo branch checkout>
"""

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

REPO_NAME = "Comix (danielbragge)"
REPO_SHORT_NAME = "Comix"
WEBSITE = "https://github.com/danielbragge/comix-mihon"

src = Path(sys.argv[1]).resolve()
out = Path(sys.argv[2]).resolve()

apk_dir = out / "apk"
icon_dir = out / "icon"
shutil.rmtree(apk_dir, ignore_errors=True)
apk_dir.mkdir(parents=True)
icon_dir.mkdir(parents=True, exist_ok=True)

index = []
# SHA-256 of the signing certificate, set by the workflow from the keystore
fingerprint = os.environ.get("SIGNING_FINGERPRINT") or None

for info_file in sorted(src.glob("src/*/*/build/keiyoushi-source-info.json")):
    module_dir = info_file.parent.parent
    info = json.loads(info_file.read_text())
    apks = list((module_dir / "build/outputs/apk/release").glob("*.apk"))
    if len(apks) != 1:
        sys.exit(f"Expected one release APK in {module_dir}, found {len(apks)}")
    apk = apks[0]
    shutil.copy(apk, apk_dir / apk.name)

    icon = module_dir / "res/mipmap-xxxhdpi/ic_launcher.png"
    if icon.exists():
        shutil.copy(icon, icon_dir / f"{info['packageName']}.png")

    if fingerprint is None:
        cert = subprocess.run(
            ["keytool", "-printcert", "-jarfile", str(apk)],
            capture_output=True, text=True, check=True,
        ).stdout
        match = re.search(r"SHA256:\s*([0-9A-F:]+)", cert)
        if not match:
            sys.exit("Could not read the APK signing certificate")
        fingerprint = match.group(1).replace(":", "").lower()

    lang = info["sources"][0]["lang"] if info["sources"] else "all"
    index.append({
        "name": f"Tachiyomi: {info['name']}",
        "pkg": info["packageName"],
        "apk": apk.name,
        "lang": lang,
        "code": info["versionCode"],
        "version": info["versionName"],
        # contentWarning: 2 = mixed, 3 = NSFW
        "nsfw": 1 if info["contentWarning"] >= 2 else 0,
        "sources": [
            {"id": s["id"], "lang": s["lang"], "name": s["name"], "baseUrl": s["baseUrl"]}
            for s in info["sources"]
        ],
    })

if not index:
    sys.exit("No built extensions found")

(out / "index.min.json").write_text(json.dumps(index, separators=(",", ":")))
(out / "index.json").write_text(json.dumps(index, indent=2))
(out / "repo.json").write_text(json.dumps({
    "meta": {
        "name": REPO_NAME,
        "shortName": REPO_SHORT_NAME,
        "website": WEBSITE,
        "signingKeyFingerprint": fingerprint,
    },
}, indent=2))
print(f"Published {len(index)} extension(s), signing fingerprint {fingerprint}")
