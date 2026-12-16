import io,json,struct,zipfile
import numpy as np
import pytest
import soundfile as sf
from tools.modular_soundmatch import audio_encode,audio_decode,safe,sha,apply_delta,encoded

@pytest.mark.parametrize('subtype',['PCM_16','PCM_24','FLOAT'])
def test_audio_container_and_pcm_identity(subtype):
 x=np.array([[.25,-.5],[0.,.125]]*1200,dtype='float64');b=io.BytesIO();sf.write(b,x,44100,format='WAV',subtype=subtype)
 raw=b.getvalue();blob,recipe=audio_encode(raw,'.wav');assert recipe['codec']=='wav-flac';assert audio_decode(blob,recipe)==raw

def test_float_detail_not_quantized():
 b=io.BytesIO();sf.write(b,np.array([.123456789,-0.0],dtype='float32'),44100,format='WAV',subtype='FLOAT');raw=b.getvalue();blob,r=audio_encode(raw,'.wav');assert r['codec']=='raw'and blob==raw

@pytest.mark.parametrize('name',['../escape','x\\..\\escape','C:/escape','//server/share'])
def test_restore_paths(tmp_path,name):
 with pytest.raises(ValueError):safe(tmp_path,name)

def test_delta_refuses_dirty_and_preserves_unrelated(tmp_path):
 dest=tmp_path/'restored';dest.mkdir();(dest/'settings.json').write_bytes(b'old');(dest/'history').write_bytes(b'keep');h=sha(b'new');z=tmp_path/'delta.zip'
 with zipfile.ZipFile(z,'w')as f:
  f.writestr('objects/'+h,b'new');f.writestr('delta.json',encoded({'files':{h:{'object':h,'encoding':{'codec':'raw'},'paths':['settings.json']}},'prior_paths':{'settings.json':sha(b'old')}}))
 (dest/'settings.json').unlink()
 with pytest.raises(ValueError,match='Missing base'):apply_delta(z,dest)
 (dest/'settings.json').write_bytes(b'dirty')
 with pytest.raises(ValueError,match='Dirty'):apply_delta(z,dest)
 (dest/'settings.json').write_bytes(b'old');apply_delta(z,dest);assert (dest/'settings.json').read_bytes()==b'new'and(dest/'history').read_bytes()==b'keep'
