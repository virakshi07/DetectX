import requests

AI_URL = "http://127.0.0.1:8001/analyze"

def analyze_image(image_url: str):
    try:
        response = requests.post(
            AI_URL,
            json={"image_url": image_url},
            timeout=5
        )
        data = response.json()

        return {
            "severity": data.get("severity"),
            "confidence": data.get("confidence"),
            "department": data.get("department")
        }

    except Exception as e:
        print("AI failed:", e)
        return None