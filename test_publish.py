from unittest.mock import patch,Mock
from tempfile import TemporaryDirectory
from publishing import upload,origin,Path
def mock(code,headers={}):
 return Mock(status_code=code,headers=headers,json=lambda:{'id':'verified'})
with TemporaryDirectory() as d,patch('publishing.keyring') as vault:
 file=Path(d)/'test.mp4';file.write_bytes(bytes(5000000))
 vault.get_password.return_value=None
 session=Mock()
 session.post.return_value=mock(200,{'Location':origin+'/session'})
 session.put.side_effect=[mock(308,{'Range':'bytes=0-4194303'}),mock(503),mock(308,{'Range':'bytes=0-4499999'}),mock(201)]
 with patch('publishing.time.sleep'):
  assert upload(session,file,{},'tag',lambda:True,lambda *_:None)['id']=='verified'
 assert session.put.call_args_list[-1].kwargs['headers']['Content-Range']=='bytes 4500000-4999999/5000000'
 print('Authorized-session mock recovered from interrupted transfer')
