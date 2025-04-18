def extract_token_from_header(auth_header: str):
    if not auth_header:
        return None
    try:
        token = auth_header.split(' ')[1].replace('"', '') 
        return token
    except IndexError:
        return None
