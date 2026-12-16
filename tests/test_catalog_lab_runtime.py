import json
import shutil
import subprocess
from pathlib import Path
import pytest
from skell_sound_match.wav_only.excerpt_battle import PAGE


def test_filters_protection_and_complete_export(tmp_path):
    node=shutil.which('node')
    if not node:pytest.skip('Node required')
    groups=[dict(title='Protected original',note='',family='original',stage='main',category='protected',reviewable=False,tracks=[dict(role='Reference',sha256='a')]),dict(title='Other delay',note='',family='other',stage='delay',category='unresolved',reviewable=True,tracks=[dict(role='Reference',sha256='b'),dict(role='A',sha256='c')])]
    payload=dict(round='test',session='test',groups=groups,assets={},catalog=dict(covered=2,required=2,missing_assets=['Free'],missing_checkpoints=['checkpoint'],approved_presets=['original']))
    html=PAGE.replace('/*DATA*/',json.dumps(payload));script=html.split('<script>')[1].split('</script>')[0]
    target=tmp_path/'lab.cjs';target.write_text(script,encoding='utf8')
    Path(str(target)+'.json').write_text(json.dumps(payload),encoding='utf8')
    harness=Path(__file__).with_name('catalog_lab_runtime.cjs')
    result=subprocess.run([node,str(harness),str(target)],capture_output=True,text=True)
    assert result.returncode==0,result.stdout+result.stderr
    assert 'PASS' in result.stdout
