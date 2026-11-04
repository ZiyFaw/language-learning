"""Select an available iPhone matching the selected Xcode simulator SDK version."""

import json
import subprocess

sdk = subprocess.check_output(["xcrun", "--sdk", "iphonesimulator", "--show-sdk-version"], text=True).strip()
version = "-".join(sdk.split(".")[:2])
inventory = json.loads(subprocess.check_output(["xcrun", "simctl", "list", "devices", "available", "--json"]))
for runtime, devices in sorted(inventory["devices"].items()):
    if runtime.endswith(f"iOS-{version}"):
        for device in devices:
            if "iPhone" in device["name"]:
                print(f"platform=iOS Simulator,id={device['udid']}")
                raise SystemExit(0)
raise SystemExit(f"No iPhone runtime matching selected Xcode SDK {sdk}; install that runtime.")
