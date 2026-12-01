import requests

BACKEND_URL = "http://127.0.0.1:8000/spans"


def export_span(span_dict):
    try:
        response = requests.post(BACKEND_URL, json=span_dict, timeout=15)
        if response.status_code == 200:
            return True
        else:
            print(f"[exporter] Failed to send span: {response.status_code} {response.text}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"[exporter] Error sending span: {e}")
        return False