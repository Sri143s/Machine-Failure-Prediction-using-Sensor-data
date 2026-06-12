import requests

url = 'http://127.0.0.1:5000/predict'
data = {
    'footfall': '12.0',
    'tempMode': '10.0',
    'AQ': '21.0',
    'USS': '56.0',
    'CS': '89.0',
    'VOC': '74.0',
    'RP': '32.0',
    'IP': '96.0',
    'Temperature': '55.0'
}

try:
    response = requests.post(url, data=data)
    print("Status Code:", response.status_code)
    print("----- Response Text -----")
    print(response.text[:2000]) # Print first 2000 chars
    print("-------------------------")
    print("Saving full response to response.html...")
    with open('response.html', 'w', encoding='utf-8') as f:
        f.write(response.text)
except Exception as e:
    print("Error connecting to server:", str(e))
