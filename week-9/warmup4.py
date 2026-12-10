#warmup4

import requests

url = "https://thisurldoesnotexist.example.com"

try:
    response = requests.get(url, timeout=10)
except requests.exceptions.RequestException:
    print("Error: Could not reach the server. Check your connection and try again.")
else:
    if response.status_code != 200:
        print(f"Error: Request failed with status code {response.status_code}.")
    else:
        print("Status code:", response.status_code)
        print("Response:", response.json())