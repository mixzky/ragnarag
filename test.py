import urllib.request, urllib.error
req = urllib.request.Request('http://localhost:8000/api/chat', data=b'{"query": "test"}', headers={'Content-Type': 'application/json'})
try:
    print(urllib.request.urlopen(req).read().decode())
except urllib.error.HTTPError as e:
    print(e.read().decode())
