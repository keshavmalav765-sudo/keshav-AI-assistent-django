import json
import os
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from google import genai
from google.genai import types


@csrf_exempt
def interview_chat(request):
    if request.method != "POST":
        return JsonResponse({"error": "Only POST requests are allowed."}, status=405)

    try:
        body = json.loads(request.body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return JsonResponse({"error": "Invalid JSON body."}, status=400)

    message = (body.get("message") or "").strip()
    if not message:
        return JsonResponse({"error": "message is required."}, status=400)

    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        return JsonResponse({"error": "GEMINI_API_KEY is missing on server."}, status=500)

    try:
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=message,
            config=types.GenerateContentConfig(
                system_instruction=(
                    "You are a concise, practical technical interviewer. "
                    "Ask one focused follow-up question after answering."
                )
            ),
        )
        reply = (response.text or "").strip()
        return JsonResponse({"reply": reply}, status=200)
    except Exception as exc:
        return JsonResponse(
            {"error": "Failed to get response from Gemini API.", "details": str(exc)},
            status=502,
        )