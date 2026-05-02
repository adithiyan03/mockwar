"""Setup Firebase project and web app via REST API."""
import json
import os
import sys
import time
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
        body = e.read().decode()
        print(f"HTTP {e.code}: {body[:500]}")
        return json.loads(body) if body else {}, e.code

# Step 1: Add Firebase to the GCP project
print("Step 1: Adding Firebase to project...")
result, status = api_call("POST", f"https://firebase.googleapis.com/v1beta1/projects/{PROJECT_ID}:addFirebase", {})
if status in (200, 409):
    print(f"  Firebase added (status={status})")
    # Wait for operation to complete
    if "name" in result:
        op_name = result["name"]
        for _ in range(30):
            op_result, _ = api_call("GET", f"https://firebase.googleapis.com/v1beta1/{op_name}")
            if op_result.get("done"):
                print("  Operation completed.")
                break
            time.sleep(2)
elif status == 403:
    print("  403: Firebase may already be initialized or permissions issue.")
    print("  Trying to list web apps directly...")

# Step 2: List existing web apps
print("\nStep 2: Listing existing web apps...")
result, status = api_call("GET", f"https://firebase.googleapis.com/v1beta1/projects/{PROJECT_ID}/webApps")
apps = result.get("apps", [])

if not apps:
    print("  No web apps found. Creating one...")
    # Step 3: Create a web app
    result, status = api_call("POST", f"https://firebase.googleapis.com/v1beta1/projects/{PROJECT_ID}/webApps", {"displayName": "SyncFlow"})
    if "name" in result:
        op_name = result["name"]
        for _ in range(30):
            op_result, _ = api_call("GET", f"https://firebase.googleapis.com/v1beta1/{op_name}")
            if op_result.get("done"):
                app_name = op_result.get("response", {}).get("name", "")
                print(f"  Web app created: {app_name}")
                break
            time.sleep(2)
        # Re-list
        result, status = api_call("GET", f"https://firebase.googleapis.com/v1beta1/projects/{PROJECT_ID}/webApps")
        apps = result.get("apps", [])

if apps:
    app = apps[0]
    app_name = app["name"]
    app_id = app.get("appId", "")
    print(f"  Found app: {app_name} (appId={app_id})")

    # Step 4: Get SDK config
    print("\nStep 3: Fetching SDK config...")
    config_result, status = api_call("GET", f"https://firebase.googleapis.com/v1beta1/{app_name}/config")
    print(json.dumps(config_result, indent=2))
else:
    print("  ERROR: Could not create or find web apps.")
    print("  Please create a Firebase web app manually at https://console.firebase.google.com")
    sys.exit(1)
