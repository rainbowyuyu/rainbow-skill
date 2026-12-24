"""Behavioral checks: malformed evidence must not pass as a usable source."""
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

spec=importlib.util.spec_from_file_location('validate_kb',Path(__file__).parents[1]/'scripts/validate_kb.py')
module=importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

class ValidateKB(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        (self.root/'audio.flac').write_bytes(b'fixture; decode not part of schema validation')
        self.index={'schema_version':1,'lectures':[{'id':'talk-1','meta':'meta.json'}]}
        self.meta={'id':'talk-1','speaker':'Speaker','title':'Topic','coverage':'Partial recording',
            'evidence':[{'id':'a1','kind':'audio','path':'audio.flac','start':0,'end':5,'duration':10}],
            'claims':[{'id':'c1','text':'A reported mechanism','status':'source_claim','evidence_ids':['a1']}]}

    def run_validation(self):
        for filename,value in [('index.json',self.index),('meta.json',self.meta)]:
            (self.root/filename).write_text(json.dumps(value),encoding='utf-8')
        return module.validate(self.root)

    def test_valid_linked_source(self):
        self.assertEqual(self.run_validation(),[])

    def test_unverified_candidate_can_have_no_source_claims(self):
        self.meta['evidence']=[]
        self.meta['claims'][0].update(status='unresolved',evidence_ids=[])
        self.assertEqual(self.run_validation(),[])

    def test_reject_path_escape_missing_and_absolute_forms(self):
        for path in ['../outside','missing.flac','/etc/passwd','C:/outside.txt','C:outside.txt','\\outside.txt','\\\\host\\share\\file']:
            with self.subTest(path=path):
                self.meta['evidence'][0]['path']=path
                self.assertTrue(self.run_validation())

    def test_missing_evidence_file(self):
        (self.root/'audio.flac').unlink()
        self.assertTrue(self.run_validation())

    def test_duplicate_ids(self):
        for key in ['evidence','claims']:
            with self.subTest(key=key):
                self.meta[key].append(self.meta[key][0].copy())
                self.assertTrue(self.run_validation())
                self.meta[key].pop()
        self.index['lectures']*=2
        self.assertTrue(self.run_validation())

    def test_identity_mismatch(self):
        self.meta['id']='other-talk'
        self.assertTrue(self.run_validation())

    def test_required_metadata(self):
        self.meta['coverage']=' '
        self.assertTrue(self.run_validation())

    def test_invalid_audio_boundaries(self):
        for start,end,duration in [(-1,5,10),(5,5,10),(6,5,10),(0,11,10),(0,5,-1),
                                    (0,float('inf'),10),(0,5,float('nan')),(True,5,10),('0',5,10)]:
            with self.subTest(times=(start,end,duration)):
                self.meta['evidence'][0].update(start=start,end=end,duration=duration)
                self.assertTrue(self.run_validation())

    def test_unknown_evidence_and_status(self):
        self.meta['claims'][0]['evidence_ids']=['missing']
        self.assertTrue(self.run_validation())
        self.meta['claims'][0].update(evidence_ids=['a1'],status='proven')
        self.assertTrue(self.run_validation())

    def test_source_claim_needs_evidence(self):
        self.meta['claims'][0]['evidence_ids']=[]
        self.assertTrue(self.run_validation())

    def test_bad_schema_type(self):
        self.index['schema_version']=True
        self.assertTrue(self.run_validation())

    def test_invalid_json(self):
        (self.root/'index.json').write_text('{broken',encoding='utf-8')
        self.assertTrue(module.validate(self.root))

if __name__=='__main__': unittest.main()
