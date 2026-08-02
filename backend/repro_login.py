from app import app

client = app.test_client()
resp = client.post('/register', data={'name':'test','email':'test@example.com','password':'123'}, follow_redirects=True)
print('register', resp.status_code, resp.request.path)
print(resp.get_data(as_text=True)[:1000])
resp2 = client.post('/login', data={'email':'test@example.com','password':'123'}, follow_redirects=True)
print('login', resp2.status_code, resp2.request.path)
print(resp2.get_data(as_text=True)[:2000])
