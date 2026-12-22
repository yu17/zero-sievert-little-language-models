"""Exercise the update path with a temporary author folder and a synthetic account."""
import configparser
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, main
from unittest.mock import patch
import zipfile

import workshop as ws


class WorkshopTest(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        private = Path(tmp.name)
        ref = private / 'owner-meta.ini'
        overrides = patch.multiple(ws, PRIVATE=private, REFERENCE=ref)
        overrides.start()
        self.addCleanup(overrides.stop)
        self.folder = private / ws.MOD
        self.folder.mkdir()
        self.meta = self.folder / 'meta.ini'
        self.path = private / f'update-{ws.ITEM}-{ws.VERSION}.zip'
        with zipfile.ZipFile(ws.PACKAGE) as package:
            self.manual = package.read(ws.MOD + '/meta.ini').decode()
        self.owner = self.manual + '[leave blank]\nworkshop_id="3860904958"\nauthor_id="42.000000"\n'
        ref.write_text(self.owner)
        self.meta.write_text(self.owner)

    def test_only_metadata_changes(self):
        ws.run(self.folder, stage=True)
        with zipfile.ZipFile(ws.PACKAGE) as base, zipfile.ZipFile(self.path) as update:
            files = [n for n in base.namelist() if not n.endswith('/')]
            self.assertCountEqual(files, update.namelist())
            self.assertEqual([n for n in files if base.read(n) != update.read(n)], [ws.MOD+'/meta.ini'])
            update.extractall(self.folder.parent)
        self.assertEqual(self.meta.read_text(), self.owner)
        ws.run(self.folder, stage=False)
        self.meta.write_text(self.manual)
        with self.assertRaises(ValueError):
            ws.run(self.folder, stage=False)
        self.meta.write_text(self.owner)
        (self.folder/'init.script').write_text('changed')
        with self.assertRaises(ValueError):
            ws.run(self.folder, stage=False)

    def test_no_creation_fallback(self):
        for bad in [self.manual, self.owner.replace(ws.ITEM,'0'), self.owner.replace(ws.ITEM,'12345'),
                    self.owner.replace('42.000000','41.000000'), self.owner.replace('author_id','bad'),
                    self.owner.replace(ws.IDENTITY['id'],'wrong.mod'),
                    self.owner.replace('[leave blank]', '[mod]'), self.owner+'workshop_id=0\n']:
            self.meta.write_text(bad)
            with self.assertRaises((ValueError,configparser.Error)):
                ws.run(self.folder, stage=True)
            self.assertFalse(self.path.exists())
            self.assertEqual(self.meta.read_text(), bad)

    def test_rename_changes_folder_and_mod_id_but_preserves_workshop_item(self):
        prior = self.folder.with_name('Earlier Release')
        self.folder.rename(prior)
        original = (self.owner.replace(ws.TITLE, prior.name).replace(ws.VERSION, 'v0.4.1')
                    .replace(ws.IDENTITY['id'], 'fishy.earlierrelease'))
        ws.REFERENCE.write_text(original)
        (prior/'meta.ini').write_text(original)
        ws.run(prior, stage=True)
        self.assertEqual((prior/'meta.ini').read_text(), original)
        with zipfile.ZipFile(self.path) as package:
            self.assertEqual({n.split('/')[0] for n in package.namelist()}, {'Little Language Models'})
            meta = package.read('Little Language Models/meta.ini').decode()
            package.extractall(prior.parent)
        self.assertIn('name=Little Language Models\n', meta)
        self.assertIn('id=fishy.littlelanguagemodels\n', meta)
        self.assertNotIn('fishy.earlierrelease', meta)
        self.assertEqual(meta.partition('[leave blank]')[2], original.partition('[leave blank]')[2])
        ws.run(self.folder, stage=False)
        with self.assertRaises(ValueError):
            ws.run(prior, stage=False)
        with self.assertRaises(ValueError):
            ws.metadata(self.manual.replace(ws.TITLE, prior.name).encode(), owner=False)
        (prior/'meta.ini').write_text(original.replace('fishy.earlierrelease', 'fishy.other'))
        with self.assertRaises(ValueError):
            ws.run(prior, stage=True)

    def test_reject_outdated_mod_id_even_with_current_title_and_version(self):
        stale = self.folder.parent/'stale-id.zip'
        current = ws.IDENTITY['id'].encode()
        with zipfile.ZipFile(ws.PACKAGE) as base, zipfile.ZipFile(stale, 'w') as z:
            for entry in base.namelist():
                data = base.read(entry)
                if entry == ws.MOD+'/meta.ini':
                    data = data.replace(current, b'fishy.earlierrelease')
                z.writestr(entry, data)
        with patch.object(ws, 'PACKAGE', stale), self.assertRaisesRegex(ValueError, 'Wrong mod identity'):
            ws.run(self.folder, stage=True)
        self.assertFalse(self.path.exists())
        self.meta.write_bytes(self.owner.encode().replace(current, b'fishy.earlierrelease'))
        for stage in (True, False):
            with self.assertRaisesRegex(ValueError, 'Wrong mod identity'):
                ws.run(self.folder, stage=stage)

    def test_reject_old_archive_root(self):
        stale = self.folder.parent/'old-root.zip'
        with zipfile.ZipFile(ws.PACKAGE) as base, zipfile.ZipFile(stale, 'w') as z:
            for entry in base.namelist():
                z.writestr(entry.replace(ws.MOD+'/', 'Earlier Release/', 1), base.read(entry))
        with patch.object(ws,'PACKAGE',stale), self.assertRaisesRegex(ValueError,'Unexpected archive path'):
            ws.run(self.folder, stage=True)
        self.assertFalse(self.path.exists())

    def test_reject_stale_candidate_with_same_version(self):
        stale = self.folder.parent/'stale.zip'
        for missing in ('init.script', 'items/return_flight.png'):
            with zipfile.ZipFile(ws.PACKAGE) as base, zipfile.ZipFile(stale, 'w') as z:
                for entry in base.namelist():
                    if entry != ws.MOD+'/'+missing:
                        z.writestr(entry, base.read(entry))
                    elif missing == 'init.script':
                        z.writestr(entry, b'-- earlier revision without the six items')
            with patch.object(ws,'PACKAGE',stale), self.assertRaisesRegex(ValueError,'Item script'):
                ws.run(self.folder, stage=True)
            self.assertFalse(self.path.exists())


if __name__ == '__main__':
    main()
