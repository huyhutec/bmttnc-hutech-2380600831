import requests

BASE_URL = "http://127.0.0.1:5000/api"


def call_api(algorithm, action, payload=None):
    url = f"{BASE_URL}/{algorithm}/{action}"
    try:
        if payload is None:
            response = requests.get(url, timeout=15)
        else:
            response = requests.post(url, json=payload, timeout=15)
    except requests.RequestException as error:
        lab = "lab-02" if algorithm == "caesar" else "lab-03"
        raise ValueError(f"Cannot connect. Run {lab}/api.py on port 5000.") from error

    try:
        data = response.json()
    except ValueError as error:
        lab = "lab-02" if algorithm == "caesar" else "lab-03"
        raise ValueError(f"HTTP {response.status_code}. Check that {lab}/api.py is running.") from error
    if not response.ok:
        raise ValueError(data.get("error", f"HTTP {response.status_code}"))
    return data
