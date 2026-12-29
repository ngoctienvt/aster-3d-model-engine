import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class EnvironmentSyncTest(unittest.TestCase):
    def test_incremental_delivery(self):
        props = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as folder:
            dest = Path(folder)
            manifest = dest / 'manifest.json'

            def sync(ids, *options, success=True):
                result = subprocess.run([
                    sys.executable, str(props / 'sync_environment.py'), 'cultivation-together',
                    '--dest', folder, '--only', ids, *options,
                ], capture_output=True, text=True)
                self.assertEqual(result.returncode == 0, success, result.stderr)
                return json.loads(manifest.read_text(encoding='utf-8'))

            names = ['ct_well', 'ct_stove', 'ct_store']
            for name in names:
                if not (props / 'out' / name / f'{name}.glb').is_file():
                    self.skipTest('Build ct_well,ct_stove,ct_store before running the delivery test')
            first = sync(names[0], '--merge')
            self.assertEqual(first['count'], 1)
            merged = sync('ct_stove,ct_store', '--merge', '--budget-mb', '120')
            self.assertEqual(merged['count'], 3)
            self.assertEqual(merged['budgetMB'], 120)
            self.assertEqual({item['id'] for item in merged['assets']}, set(names))
            self.assertEqual(merged['totalBytes'], sum(file.stat().st_size for file in dest.glob('*.glb')))
            for item in merged['assets']:
                self.assertEqual(item['sha256'], hashlib.sha256((dest / item['file']).read_bytes()).hexdigest())
            merged['assets'][0]['category'] = 'obsolete'
            manifest.write_text(json.dumps(merged), encoding='utf-8')
            (dest / 'ct_store.glb').unlink()
            limited = sync('ct_well', '--merge', '--budget-mb', str(first['totalBytes'] / 1048576), success=False)
            self.assertFalse(limited['withinBudget'])
            self.assertEqual(limited['count'], 2)
            self.assertEqual(limited['assets'][0], first['assets'][0])
            self.assertEqual(limited['assets'][1]['id'], 'ct_stove')
            self.assertEqual(sync('ct_stove')['count'], 1)


if __name__ == '__main__':
    unittest.main()
