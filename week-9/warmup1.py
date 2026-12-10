#warmup1 real

import requests

response = requests.get("https://api.agify.io/?name=michael")

print("Status code:", response.status_code)
print("Response:", response.json())