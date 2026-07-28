from fastapi import FastAPI, Request
import json
app = FastAPI()
@app.get("/")
def greet():
    return {"message":"Hello"}



@app.post("/github/webhook")
async def webhookController(request: Request):
    content_type = request.headers.get("content-type", "")
    
    try:
        if "application/json" in content_type:
            print("application/json")
            payload = await request.json()
        elif "application/x-www-form-urlencoded" in content_type:
            print("application/x-www-form-urlencoded")
            form_data = await request.form()
            payload = json.loads(form_data.get("payload", "{}"))
        else:
            print("Fallback attempt")
            # Fallback attempt
            raw_body = await request.body() 
            payload = json.loads(raw_body.decode("utf-8"))
            
        print("Webhook received:")
        print(payload)
        return {"status": "success"}

    except Exception as e:
        print(f"Error processing webhook: {e}")
        raise HTTPException(status_code=400, detail="Invalid payload format")