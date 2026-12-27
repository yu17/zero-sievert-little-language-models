"""Exercise installation and slot refresh using only temporary, synthetic profiles."""
import configparser
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, main
from unittest.mock import patch
import zipfile

import prepare_testing as prep
import workshop as ws


class WorkshopTest(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.folder = self.root/'game/Mods'/ws.MOD
        self.folder.mkdir(parents=True)
        self.meta = self.folder/'meta.ini'
        self.backups = self.root/'backups'
        self.profile = self.root/'profile'
        self.profile.mkdir()
        self.source = self.profile/prep.SOURCE
        self.target = self.profile/prep.TARGET
        self.source.write_text(json.dumps({'format':'json','data':{'general':{'progress':2}}}))
        self.target.write_bytes(b'previous slot 3')
        (self.profile/'save_shared_1.dat').write_bytes(b'untouched')
        ref = self.root/'owner-meta.ini'
        with zipfile.ZipFile(ws.PACKAGE) as package:
            self.manual = package.read(ws.MOD + '/meta.ini').decode()
        self.owner = self.manual + '[leave blank]\nworkshop_id="3860904958"\nauthor_id="42.000000"\n'
        ref.write_text(self.owner.replace(ws.TITLE,'Earlier Release').replace(ws.IDENTITY['id'],'fishy.previous'))
        self.meta.write_text(self.owner.replace(ws.VERSION,'v0.4.2').replace('\n','\r\n'))
        (self.folder/'stale.txt').write_text('remove on successful upgrade')
        for override in [patch.object(ws,'REFERENCE',ref),patch.object(prep,'check_closed')]:
            override.start()
            self.addCleanup(override.stop)

    def install(self):
        return prep.install(self.folder, self.profile, self.backups)

    def snapshot(self):
        return {p.relative_to(self.root):p.read_bytes() for base in [self.profile,self.folder]
                for p in base.rglob('*') if p.is_file()}

    def test_one_build_and_verified_backups(self):
        original = self.source.read_bytes()
        backup = self.install()
        with zipfile.ZipFile(ws.PACKAGE) as package:
            for name in package.namelist():
                if not name.endswith('/') and name != ws.MOD+'/meta.ini':
                    self.assertEqual(package.read(name),(self.folder.parent/name).read_bytes())
        self.assertEqual(self.meta.read_text(),self.owner)
        self.assertFalse((self.folder/'stale.txt').exists())
        self.assertEqual((backup/prep.SOURCE).read_bytes(),original)
        self.assertEqual((backup/prep.TARGET).read_bytes(),b'previous slot 3')
        self.assertEqual(self.source.read_bytes(),original)
        self.assertEqual(self.target.read_bytes(),original)
        self.assertFalse(self.target.samefile(self.source))
        self.assertFalse(any(self.root.rglob('*.zip')))
        self.target.write_bytes(b'finished testing')
        self.assertEqual(self.source.read_bytes(),original)
        again = self.install()
        self.assertNotEqual(again,backup)
        self.assertEqual((again/prep.TARGET).read_bytes(),b'finished testing')
        self.assertEqual(self.target.read_bytes(),original)
        self.assertEqual((self.profile/'save_shared_1.dat').read_bytes(),b'untouched')
        (self.folder/'init.script').write_text('modified')
        with self.assertRaises(ValueError):
            ws.check(self.folder)

    def test_no_creation_fallback(self):
        for bad in [self.manual, self.owner.replace(ws.ITEM,'0'), self.owner.replace(ws.ITEM,'12345'),
                    self.owner.replace('42.000000','41.000000'), self.owner.replace('author_id','bad'),
                    self.owner.replace(ws.IDENTITY['id'],'fishy.unrelated'),
                    self.owner.replace('[leave blank]', '[mod]'), self.owner+'workshop_id=0\n']:
            with self.subTest():
                self.meta.write_text(bad)
                before = self.snapshot()
                with self.assertRaises((ValueError,configparser.Error)):
                    self.install()
                self.assertEqual(before,self.snapshot())
                self.assertFalse(self.backups.exists())

    def test_failed_save_write_restores_installation(self):
        before = self.snapshot()
        write = prep.write_checked
        def fail(path,data):
            if path.name==prep.TARGET and path.parent.parent==self.profile:
                raise OSError('simulated full disk')
            write(path,data)
        with patch.object(prep,'write_checked',fail), self.assertRaises(OSError):
            self.install()
        self.assertEqual(before,self.snapshot())

    def test_running_game_and_bad_source(self):
        before = self.snapshot()
        prep.check_closed.side_effect = ValueError('running')
        with self.assertRaises(ValueError):
            self.install()
        self.assertEqual(before,self.snapshot())
        prep.check_closed.side_effect = None
        self.source.write_text('{}')
        before = self.snapshot()
        with self.assertRaises(ValueError):
            self.install()
        self.assertEqual(before,self.snapshot())

    def test_changed_slot_during_copy(self):
        write = prep.write_checked
        def save_changed(path,data):
            write(path,data)
            if path.name=='SHA256SUMS':
                self.source.write_text(json.dumps({'format':'json','data':{'general':{'progress':3}}}))
        with patch.object(prep,'write_checked',save_changed), self.assertRaisesRegex(ValueError,'changed'):
            self.install()
        self.assertEqual(self.target.read_bytes(),b'previous slot 3')
        self.assertTrue((self.folder/'stale.txt').exists())
        self.assertEqual(json.loads(self.source.read_text())['data']['general']['progress'],3)

    def test_required_placeholders_cannot_disappear_in_every_language(self):
        # Cross-language comparison alone cannot catch the same omission in every file.
        original = ws.loc.read
        for key, word in [('counts', '[S]'), ('young_home', '[NAME]'), ('young_days', '[N]')]:
            def omitted(stem):
                source = original(stem)
                if key == 'counts' and stem == 'checkin':
                    source[key] = [s.replace(word, '') for s in source[key]]
                elif key != 'counts' and stem in ('words', 'review-zh-Hans', 'review-zh-Hant'):
                    source['claude'][key] = source['claude'][key].replace(word, '')
                return source
            with self.subTest(key=key), patch.object(ws.loc, 'read', omitted):
                with self.assertRaisesRegex(ValueError, key):
                    ws.loc.catalogs()

    def test_reject_wrong_identity_missing_assets_or_stale_commentary(self):
        stale_text = {
            'handler': b'bc_raid_tick = func()',
            'bunker': b'bc_cover = func(',
            'caption': b'"llm.claude.last_retry.1"',
            'picker': b'prompt: "llm.checkin.prompt"',
        }
        for case in ('folder','id','init.script','items/return_flight.png','lang/english.csv',
                     'lang/chinese_simplified.csv','lang/chinese_traditional.csv',
                     'home/digital-small.png','home/digital-large.png','home/gpu.png','home/gpu-basin.png',
                     'home/gpu-basin-left.png','home/gpt-youth.png',*stale_text):
            with self.subTest(case=case):
                stale = self.root/'stale.zip'
                with zipfile.ZipFile(ws.PACKAGE) as base, zipfile.ZipFile(stale, 'w') as z:
                    for entry in base.namelist():
                        if entry == ws.MOD+'/'+case:
                            continue
                        data = base.read(entry)
                        if case=='id' and entry==ws.MOD+'/meta.ini':
                            data = data.replace(ws.IDENTITY['id'].encode(), b'fishy.previous')
                        if case in stale_text and entry==ws.MOD+'/init.script':
                            self.assertIn(stale_text[case],data)
                            data = data.replace(stale_text[case],b'outdated')
                        if case=='folder':
                            entry = entry.replace(ws.MOD+'/', 'Earlier Release/', 1)
                        z.writestr(entry,data)
                before = self.snapshot()
                with patch.object(ws,'PACKAGE',stale), self.assertRaises((ValueError, KeyError)):
                    self.install()
                self.assertEqual(before,self.snapshot())


if __name__ == '__main__':
    main()
