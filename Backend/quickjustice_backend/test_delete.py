
import requests

BASE_URL = 'http://127.0.0.1:8000/api'

# 1. Get List of complaints to find an ID
try:
    response = requests.get(f'{BASE_URL}/complaints/')
    if response.status_code == 200:
        complaints = response.json()
        if complaints:
            # Pick the last one to delete (safest, or create one first)
            target = complaints[0]
            cid = target['id']
            print(f"Attempting to delete Complaint ID: {cid}")
            
            # 2. Delete it
            del_response = requests.delete(f'{BASE_URL}/complaints/{cid}/')
            print(f"Delete Status: {del_response.status_code}")
            print(f"Delete Content: {del_response.text}")
        else:
            print("No complaints found to delete.")
    else:
        print(f"Failed to fetch list: {response.status_code}")

except Exception as e:
    print(f"Error: {e}")
