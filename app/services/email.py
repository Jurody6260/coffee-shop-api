import asyncio

async def send_verification(email: str, code: str):
    # For demo purposes we just print verification link/code to console.
    # In production integrate with an email provider (SendGrid, SES, SMTP) and
    # send a link such as: https://your-frontend/verify?email={email}&code={code}
    print(f"[FAKE EMAIL] To: {email} — Your verification code: {code}")
    await asyncio.sleep(0)  # keep function async-friendly
