"""Download an actual D1 SQL export without displaying a signed URL or token."""
import json, os, pathlib, sys, time, urllib.request, urllib.parse
account = os.environ["CLOUDFLARE_ACCOUNT_ID"]
database = os.environ["PROINSPECT_D1_DATABASE_ID"]
token = os.environ["CLOUDFLARE_D1_EXPORT_TOKEN"]
if not all((account, database, token)):
    raise SystemExit("D1 export configuration incomplete")
url = "https://api.cloudflare.com/client/v4/accounts/" + urllib.parse.quote(account, safe="") + "/d1/database/" + urllib.parse.quote(database, safe="") + "/export"
payload = {"output_format": "polling"}
try:
    for _ in range(60):
        req = urllib.request.Request(url, data=json.dumps(payload).encode(), headers={"Authorization": "Bearer " + token, "Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=60) as res:
            response = json.load(res)
        if not response.get("success"):
            raise RuntimeError("D1 export not successful")
        result = response["result"]
        if result.get("status") == "complete":
            signed = result["result"]["signed_url"]
            if urllib.parse.urlsplit(signed).scheme != "https":
                raise RuntimeError("Unexpected export URL")
            out = pathlib.Path(sys.argv[1])
            # Signed download receives no API authorization header.
            with urllib.request.urlopen(signed, timeout=120) as data, out.open("xb") as f:
                while True:
                    block = data.read(1024 * 1024)
                    if not block:
                        break
                    f.write(block)
            if not out.stat().st_size:
                raise RuntimeError("Empty export")
            print("D1 SQL export saved.")
            break
        if result.get("status") == "error":
            raise RuntimeError("D1 export failed")
        payload["current_bookmark"] = result["at_bookmark"]
        time.sleep(3)
    else:
        raise RuntimeError("D1 export timed out")
except Exception as exc:
    # Do not include raw HTTP exceptions, response bodies, credentials or signed URLs.
    raise SystemExit("D1 export failed: " + type(exc).__name__) from None
