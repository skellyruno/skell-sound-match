import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from preview_receipts import prepare

class PreviewReceipts(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.base = self.root/'base.json'
        self.base.write_text(json.dumps({'generation': 122, 'entries': [{'id':'protected'}]}))
        self.raw = b'test fixture only; consumer validates archive'
        self.hash = hashlib.sha256(self.raw).hexdigest()
        (self.root/'winner.skellpreset').write_bytes(self.raw)
        self.receipt = {'schema':'skell.native-package-research-receipt.v1', 'status':'research_candidate_only', 'production_approved':False,'selected_sha256':self.hash,'selected_late':{'score':1.0},'candidates':[{'sha256':self.hash,'status':'safe_research','nominal_peak_dbtp':-2,'stress_peak_dbtp':-1.3}]}
        self.spec = dict(id='trial_research', artistId='trial', artist='Trial', title='Research', type='main', pair='trial', receipt=str(self.root/'receipt.json'))
        self.out = self.root/'out'

    def run_prepare(self):
        (self.root/'receipt.json').write_text(json.dumps(self.receipt))
        return prepare(self.base,[self.spec],self.out)

    def test_exact_payload(self):
        result=self.run_prepare()
        self.assertEqual(result['generation'],123)
        self.assertEqual((self.out/'trial_research.skellpreset').read_bytes(),self.raw)
        self.assertEqual(result['entries'][0]['status'],'research_only')
        self.assertEqual(result['entries'][0]['sha256'],self.hash)
        with self.assertRaises(FileExistsError):self.run_prepare()

    def test_invalid_receipts(self):
        for status, approved, peak in [('late_veto',False,-2),('research_candidate_only',True,-2),('research_candidate_only',False,0)]:
            with self.subTest(status=status,approved=approved,peak=peak):
                self.receipt.update(status=status,production_approved=approved)
                self.receipt['candidates'][0]['stress_peak_dbtp']=peak
                with self.assertRaises(ValueError):self.run_prepare()
                self.assertFalse(self.out.exists())

    def test_changed_winner(self):
        (self.root/'winner.skellpreset').write_bytes(b'different')
        with self.assertRaises(ValueError):self.run_prepare()
        self.assertFalse(self.out.exists())

    def test_identity_protected(self):
        self.spec['id']='protected'
        with self.assertRaises(ValueError):self.run_prepare()
        self.assertFalse(self.out.exists())

if __name__=='__main__':unittest.main()
