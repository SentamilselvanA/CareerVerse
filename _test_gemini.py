import asyncio
import sys
import traceback


async def main():
    from services.llm.gemini import GeminiProvider
    from core.config import settings

    print(f"API key present: {bool(settings.gemini_api_key)}")
    print(f"Model: {settings.gemini_model}")

    p = GeminiProvider()
    try:
        result = await p.generate("Reply with exactly the word: OK")
        print(f"SUCCESS: {repr(result)}")
    except Exception as exc:
        print(f"ERROR: {exc}")
        traceback.print_exc()


asyncio.run(main())
