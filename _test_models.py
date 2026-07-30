import asyncio
import sys
import traceback
import google.genai as genai
import google.genai.types as genai_types


async def try_model(api_key: str, model: str) -> None:
    client = genai.Client(api_key=api_key)
    try:
        response = await client.aio.models.generate_content(
            model=model,
            contents="Reply with exactly the word: OK",
            config=genai_types.GenerateContentConfig(temperature=0.1),
        )
        print(f"  {model}: SUCCESS -> {repr(response.text.strip())}")
    except Exception as exc:
        code = getattr(exc, 'status_code', '???')
        print(f"  {model}: {code} -> {str(exc)[:120]}")


async def main():
    from core.config import settings
    key = settings.gemini_api_key
    print(f"API key: {key[:8]}...{key[-4:]}\n")

    models = [
        "gemini-2.0-flash",
        "gemini-2.0-flash-lite",
        "gemini-1.5-flash",
        "gemini-1.5-flash-8b",
        "gemini-1.5-pro",
    ]
    for m in models:
        await try_model(key, m)


asyncio.run(main())
