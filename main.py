from fastapi import FastAPI, Request, HTTPException
from dotenv import load_dotenv
import os
import json
import hmac
import hashlib

# Load environment variables
load_dotenv()

WEBHOOK_SECRET = os.getenv("MY_SECRET_KEY")

app = FastAPI()


@app.get("/")
def greet():
    return {"message": "Hello"}


def verify_signature(secret: str, body: bytes, github_signature: str) -> bool:
    """
    Verify GitHub webhook HMAC SHA256 signature.
    """

    expected_signature = "sha256=" + hmac.new(
        secret.encode("utf-8"),
        body,
        hashlib.sha256
    ).hexdigest()

    return hmac.compare_digest(expected_signature, github_signature)


@app.post("/github/webhook")
async def webhookController(request: Request):

    # Read raw body ONLY ONCE
    body = await request.body()

    # Get GitHub signature header
    signature = request.headers.get("X-Hub-Signature-256")

    if signature is None:
        raise HTTPException(
            status_code=401,
            detail="Missing X-Hub-Signature-256 header"
        )

    # Verify HMAC signature
    if not verify_signature(WEBHOOK_SECRET, body, signature):
        raise HTTPException(
            status_code=401,
            detail="Invalid webhook signature"
        )

    print("✅ Signature Verified!")

    # Parse payload
    content_type = request.headers.get("content-type", "")

    try:
        if "application/json" in content_type:
            payload = json.loads(body.decode("utf-8"))

        elif "application/x-www-form-urlencoded" in content_type:
            form_data = await request.form()
            payload = json.loads(form_data.get("payload", "{}"))

        else:
            payload = json.loads(body.decode("utf-8"))

        print("\n===== WEBHOOK RECEIVED =====")
        print(json.dumps(payload, indent=4))
        print("============================\n")

        return {
            "status": "success",
            "message": "Webhook verified successfully"
        }

    except Exception as e:
        print(f"Error processing webhook: {e}")
        raise HTTPException(
            status_code=400,
            detail="Invalid payload format"
        )