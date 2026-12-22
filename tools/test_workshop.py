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
                    self.owner.replace('fishy.bunkercompanions','wrong.mod'),
                    self.owner.replace('[leave blank]', '[mod]'), self.owner+'workshop_id=0\n']:
            self.meta.write_text(bad)
            with self.assertRaises((ValueError,configparser.Error)):
                ws.run(self.folder, stage=True)
            self.assertFalse(self.path.exists())
            self.assertEqual(self.meta.read_text(), bad)

    def test_rename_preserves_item_and_folder(self):
        original = self.owner.replace(ws.TITLE, ws.MOD).replace(ws.VERSION, 'v0.4.1')
        ws.REFERENCE.write_text(original)
        self.meta.write_text(original)
        ws.run(self.folder, stage=True)
        self.assertEqual(self.meta.read_text(), original)
        with zipfile.ZipFile(self.path) as package:
            meta = package.read('Bunker Companions/meta.ini').decode()
        self.assertIn('name=Little Language Models\n', meta)
        self.assertEqual(meta.partition('[leave blank]')[2], original.partition('[leave blank]')[2])
        with self.assertRaises(ValueError):
            ws.metadata(self.manual.replace(ws.TITLE, ws.MOD).encode(), owner=False)


if __name__ == '__main__':
    main()
