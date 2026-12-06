import hashlib,json,zipfile
import pytest
from tools.master_development_kit import restore,verify,selected

def kit(tmp_path,name='r123/test.txt'):
 p=tmp_path/'kit.zip';data=b'original dry provenance';sha=hashlib.sha256(data).hexdigest()
 inv={'files':{name:{'sha256':sha,'bytes':len(data)}}}
 with zipfile.ZipFile(p,'w')as z:
  z.writestr('inventory.json',json.dumps(inv));z.writestr('objects/'+sha,data)
  for key in ['vocal-errors.json','missing-assets.json','VOCAL_STATUS.md','RESTORE.md']:z.writestr(key,'{}')
 return p

def test_restore_and_missing_detection(tmp_path):
 dest=tmp_path/'clean';restore(kit(tmp_path),dest);verify(dest)
 (dest/'r123/test.txt').unlink()
 with pytest.raises(ValueError,match='Missing/changed'):verify(dest)

def test_unsafe_restore_rejected(tmp_path):
 with pytest.raises(ValueError,match='Unsafe'):restore(kit(tmp_path,'../escape'),tmp_path/'clean')

@pytest.mark.parametrize('name',['..\\escape','r123\\..\\..\\escape','C:/escape','//server/share'])
def test_windows_path_forms_rejected(tmp_path,name):
 with pytest.raises(ValueError,match='Unsafe'):restore(kit(tmp_path,name),tmp_path/'clean')

def test_private_secrets_and_output_excluded(tmp_path):
 assert not selected(tmp_path,tmp_path/'r123/.env')
 assert not selected(tmp_path,tmp_path/'.aws/config')
 assert not selected(tmp_path,tmp_path/'r123/private_workspace/master_kit/x.zip')
 assert selected(tmp_path,tmp_path/'r123/private_workspace/recovery/R133/settings.json')
