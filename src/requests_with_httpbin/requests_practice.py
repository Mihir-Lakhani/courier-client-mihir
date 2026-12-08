import json
from textwrap import indent

import requests

test_url = "https://www.example.com"
response = requests.get(test_url)

print(response)

data = {"name" : "Mihir Lakhani", "message" : "Hello World"}
url2 = "https://httpbin.org/post"
response2 = requests.post(url2, json=data)

print(json.dumps(response2.json(), indent=4))

error_url = "https://httpbin.org/status/400"
good_url = "https://httpbin.org/status/202"
timeout_url = "https://httpbin.org/delay/10"

urls = ([error_url, good_url, timeout_url])
for url in urls:
    try:
        error_response = requests.get(url, timeout=5)
        error_response.raise_for_status()
        print(f"Did not raise any status error: {error_response.status_code}")
    except requests.exceptions.HTTPError as err:
        print(err)
    except requests.exceptions.Timeout as time_err:
        print(time_err)
    finally:
        print("CLEANUP")

header_url = "https://httpbin.org/headers"
header_content = {
    "X-Client": "courier/SDK/1.0"
}
header_response = requests.get(header_url, headers=header_content)

print(json.dumps(header_response.json(), indent= 4))