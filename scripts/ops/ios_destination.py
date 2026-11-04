"""Select an available iOS 18 iPhone without assuming a simulator's device name."""

import json
import subprocess

inventory = json.loads(subprocess.check_output(["xcrun", "simctl", "list", "devices", "available", "--json"]))
for runtime, devices in sorted(inventory["devices"].items(), reverse=True):
    if "iOS-18" in runtime:
        for device in devices:
            if "iPhone" in device["name"]:
                print(f"platform=iOS Simulator,id={device['udid']}")
                raise SystemExit(0)
raise SystemExit("No available iOS 18 iPhone simulator; install the pinned runtime.")
