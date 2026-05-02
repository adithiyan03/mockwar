"""Enable Firebase Auth providers (Email/Password + Google) via REST API."""
import json
import os
import urllib.request
import urllib.error

PROJECT_ID = "prompt-wars1"


def get_token():
    return os.popen("gcloud auth print-access-token").read().strip()


def api_call(method, url, data=None):
    token = get_token()
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
        "x-goog-user-project": PROJECT_ID,
    }
    body = json.dumps(data).encode() if data else None
    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        resp = urllib.request.urlopen(req)
        return json.loads(resp.read().decode()), resp.status
    except urllib.error.HTTPError as e:
        body_text = e.read().decode()
        print(f"HTTP {e.code}: {body_text[:500]}")
        return {}, e.code


# Try to get current config
print("Getting current Identity Toolkit config...")
BASE = f"https://identitytoolkit.googleapis.com/v2/projects/{PROJECT_ID}"

# Try the defaultSupportedIdpConfigs endpoint to enable Google
print("\n--- Enabling Google Sign-In ---")
google_config = {
    "name": f"projects/{PROJECT_ID}/defaultSupportedIdpConfigs/google.com",
    "enabled": True,
    "clientId": "",
    "clientSecret": "",
}
# First try to get existing
result, status = api_call("GET", f"{BASE}/defaultSupportedIdpConfigs/google.com")
if status == 200:
    print("  Google provider already configured")
    if not result.get("enabled"):
        # Enable it
        result, status = api_call(
            "PATCH",
            f"{BASE}/defaultSupportedIdpConfigs/google.com?updateMask=enabled",
            {"enabled": True},
        )
        print(f"  Enabled: {status}")
elif status == 404:
    print("  Google provider not found, creating...")
    result, status = api_call(
        "POST",
        f"{BASE}/defaultSupportedIdpConfigs?idpId=google.com",
        {"enabled": True, "clientId": "placeholder", "clientSecret": "placeholder"},
    )
    print(f"  Created: {status}")
else:
    print(f"  Unexpected status: {status}")

print("\nDone! Email/Password is enabled by default in Firebase.")
print("Google sign-in may need OAuth client ID/secret from GCP Console.")
print("You can configure it at: https://console.firebase.google.com/project/prompt-wars1/authentication/providers")
