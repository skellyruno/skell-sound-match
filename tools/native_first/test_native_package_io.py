import copy
import io
import json
import unittest
import zipfile
import native_package_io as p


class PackageIO(unittest.TestCase):
    def setUp(self):
        self.doc = dict(schemaVersion=2, name='Fixture', chain=[dict(slotId=i, type=0) for i in range(16)])
        self.doc['chain'][0].update(type=59, nativeMatchState='{"test":"' + 'x' * 300000 + '"}')

    def mutate(self, change):
        with zipfile.ZipFile(io.BytesIO(p.encode(self.doc))) as z:
            d = json.loads(z.read('preset.json'))
            members = {n:z.read(n) for n in z.namelist() if n != 'preset.json'}
        change(d, members)
        b = io.BytesIO()
        with zipfile.ZipFile(b, 'w', compression=zipfile.ZIP_DEFLATED) as z:
            z.writestr('preset.json', json.dumps(d))
            for n, data in members.items():
                z.writestr(n, data)
        return b.getvalue()

    def test_small_schema2_exact(self):
        d = copy.deepcopy(self.doc)
        d['chain'][0]['nativeMatchState'] = '{}'
        old = io.BytesIO()
        with zipfile.ZipFile(old, 'w') as z:
            z.writestr(zipfile.ZipInfo('preset.json', p.STAMP), json.dumps(d, separators=(',', ':'), allow_nan=False), compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
        self.assertEqual(p.encode(d), old.getvalue())
        self.assertEqual(p.decode(old.getvalue()), d)

    def test_large_resource_round_trip(self):
        raw = p.encode(self.doc)
        self.assertEqual(raw, p.encode(self.doc))
        d = p.decode(raw)
        self.assertEqual(d, dict(self.doc, schemaVersion=3))
        self.assertEqual(raw, p.encode(d))
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            self.assertLessEqual(z.getinfo('preset.json').file_size, p.MAX_JSON)
            self.assertEqual(z.read('states/0.nativeMatchState.utf8'), self.doc['chain'][0]['nativeMatchState'].encode())
        self.assertEqual(self.doc['schemaVersion'], 2)

    def test_multi_state(self):
        self.doc['chain'][1].update(type=38, nativeDelayState='αβ')
        self.doc['chain'][2].update(type=47, nativeFlState='hello')
        self.assertEqual(p.decode(p.encode(self.doc)), dict(self.doc, schemaVersion=3))

    def test_refusals(self):
        k = 'nativeMatchStateResource'
        cases = [
            lambda d,m: d['chain'][0][k].update(sha256='0'*64),
            lambda d,m: d['chain'][0][k].update(bytes=1),
            lambda d,m: d['chain'][0][k].update(bytes=True),
            lambda d,m: d['chain'][0][k].update(file='../escape'),
            lambda d,m: m.pop('states/0.nativeMatchState.utf8'),
            lambda d,m: m.update(extra=b'x'),
            lambda d,m: d['chain'][0].update(nativeMatchState='{}'),
            lambda d,m: d.update(schemaVersion=2),
            lambda d,m: d['chain'][0].update(hostStateResource={}),
            lambda d,m: d['chain'][0].update(type=12),
            lambda d,m: d['chain'][0].update(slotId=True),
        ]
        for i, change in enumerate(cases):
            with self.subTest(i=i), self.assertRaises(ValueError):
                p.decode(self.mutate(change))

    def test_oversized_inline_rejected(self):
        b = io.BytesIO()
        with zipfile.ZipFile(b, 'w') as z:
            z.writestr('preset.json', json.dumps(self.doc))
        with self.assertRaises(ValueError):
            p.decode(b.getvalue())

    def test_oversized_state_rejected(self):
        self.doc['chain'][0]['nativeMatchState'] = 'x'*(p.MAX_MEMBER+1)
        with self.assertRaises(ValueError):
            p.encode(self.doc)


if __name__ == '__main__':
    unittest.main()
