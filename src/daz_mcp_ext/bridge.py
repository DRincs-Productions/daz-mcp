"""Client for the existing DazScriptServer bridge, without upstream edits."""
import json
import os
from pathlib import Path
from urllib.request import Request, urlopen


class Bridge:
    def __init__(self, timeout=30):
        host = os.environ.get('DAZ_HOST', 'localhost')
        port = int(os.environ.get('DAZ_PORT', '18811'))
        self.base_url = f'http://{host}:{port}'
        self.timeout = timeout
        token_file = Path.home() / '.daz3d' / 'dazscriptserver_token.txt'
        self.token = os.environ.get('DAZ_API_TOKEN') or (
            token_file.read_text().strip() if token_file.exists() else '')

    def request(self, path, payload=None):
        headers = {'Content-Type': 'application/json'}
        if self.token:
            headers['X-API-Token'] = self.token
        request = Request(self.base_url + path, headers=headers,
                          data=None if payload is None else json.dumps(payload).encode())
        with urlopen(request, timeout=self.timeout) as response:
            return json.load(response)

    def status(self):
        return self.request('/status')

    def execute(self, script):
        response = self.request('/execute', {'script': script})
        if not response.get('success'):
            raise RuntimeError(response.get('error') or 'DAZ script failed')
        result = response.get('result')
        if isinstance(result, str):
            try:
                return json.loads(result)
            except ValueError:
                pass
        return result
