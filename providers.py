"""Only the local server reads credentials. Provider hosts are fixed."""
import json
import os
import re
import requests
from fastapi import HTTPException

DEFAULTS = {'Gemini': 'gemini-2.5-flash', 'OpenAI': 'gpt-4.1-mini'}


def configured():
    return [name for name in DEFAULTS if os.getenv(name.upper() + '_API_KEY', '').strip()]


def generate(provider, prompt, schema=None):
    if provider not in configured():
        raise HTTPException(400, 'Choose a configured provider. Check .env and restart Studio.')
    prefix = provider.upper()
    key = os.environ[prefix + '_API_KEY'].strip()
    model = os.getenv(prefix + '_MODEL') or DEFAULTS[provider]
    if not re.fullmatch(r'[a-zA-Z0-9._-]+', model):
        raise HTTPException(400, 'Invalid model name in .env')
    if schema:
        prompt += '\nReturn only a JSON object matching this schema: ' + json.dumps(schema)
    if provider == 'Gemini':
        url = f'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent'
        headers = {'x-goog-api-key': key}
        body = {'contents': [{'parts': [{'text': prompt}]}]}
        if schema:
            body['generationConfig'] = {'responseMimeType': 'application/json'}
    else:
        url = 'https://api.openai.com/v1/chat/completions'
        headers = {'Authorization': 'Bearer ' + key}
        body = {'model': model, 'messages': [{'role': 'user', 'content': prompt}]}
        if schema:
            body['response_format'] = {'type': 'json_object'}
    try:
        response = requests.post(url, headers=headers, json=body, timeout=(10, 120), allow_redirects=False)
    except requests.RequestException:
        raise HTTPException(503, provider + ' connection failed or timed out. Check internet and retry.') from None
    if response.status_code != 200:
        messages = {400: 'Check model, key and input.', 401: 'Check your API key.',
                    403: 'Check key permissions and availability.', 404: 'Check model name in .env.',
                    429: 'Check quota or billing, then retry later.'}
        raise HTTPException(429 if response.status_code == 429 else 502,
                            f'{provider} ({response.status_code}) ' + messages.get(response.status_code, 'Try later.'))
    try:
        result = response.json()
        if provider == 'Gemini':
            text = ''.join(p.get('text','') for p in result['candidates'][0]['content']['parts'] if not p.get('thought'))
        else:
            text = result['choices'][0]['message']['content']
        if not text.strip():
            raise ValueError()
        return {'response': text}
    except (ValueError, KeyError, IndexError, TypeError, AttributeError):
        raise HTTPException(502, provider + ' returned no usable text. Try another topic.') from None
