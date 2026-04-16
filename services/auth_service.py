import uuid
import time

TOKENS = {}

def login_test(username, password, user):
    if user['password'] != password:
        return None

    token = str(uuid.uuid4())
    TOKENS[token] = {
        'username': username,
        'expire': time.time() + 3600
    }

    return token

def verify_token(token):

    token_data = TOKENS.get(token)

    if not token_data:
        return False

    if token_data['expire'] < time.time():
        return False

    return True