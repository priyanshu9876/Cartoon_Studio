import os
from unittest.mock import patch
from fastapi import HTTPException
from providers import configured, generate

with patch.dict(os.environ, {'GEMINI_API_KEY':'fixture-g','OPENAI_API_KEY':'fixture-o'}, clear=True), patch('providers.requests.post') as send:
    assert configured()==['Gemini','OpenAI']
    response=send.return_value
    response.status_code=200
    for name in configured():
        response.json.return_value=({'candidates':[{'content':{'parts':[{'text':'{}'}]}}]} if name=='Gemini'
                                    else {'choices':[{'message':{'content':'{}'}}]})
        assert generate(name,'story',{'type':'object'})['response']=='{}'
        url=send.call_args.args[0]
        assert 'fixture' not in url and 'fixture' not in str(send.call_args.kwargs['json'])
        assert ('googleapis.com' if name=='Gemini' else 'api.openai.com') in url
    for status in (401,403,429,500):
        response.status_code=status
        try:generate('Gemini','story')
        except HTTPException as exc:assert str(status) in exc.detail and 'fixture' not in exc.detail
        else:raise AssertionError(status)
    os.environ.clear()
    assert configured()==[]
    try:generate('OpenAI','story')
    except HTTPException as exc:assert exc.status_code==400
    else:raise AssertionError('missing key')
print('Mock provider checks passed')
