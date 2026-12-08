"""First-use and invalid-input behavior for the local display composition CLI."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from composition import inspect_archive


class CliUsageChecks(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)

    def run_cli(self,*args):
        return subprocess.run([sys.executable,'-B',str(ROOT/'src/composition.py'),*map(str,args)],capture_output=True,text=True)

    def test_first_use_sample_check_edit_and_saved_metadata(self):
        source=self.root/'tone-input.npz';output=self.root/'result.npz'
        self.assertEqual(self.run_cli('sample','tone',source).returncode,0)
        before=hashlib.sha256(source.read_bytes()).hexdigest()
        check=self.run_cli('tone',source,'--check-only','--gain','0.8')
        self.assertEqual(check.returncode,0,check.stderr)
        report=json.loads(check.stdout)
        self.assertEqual(report['parameters'],{'gain':.8})
        self.assertEqual([x['name'] for x in report['arrays']],['base','difference'])
        self.assertFalse(output.exists())
        run=self.run_cli('tone',source,output,'--gain','0.8')
        self.assertEqual(run.returncode,0,run.stderr)
        with np.load(source,allow_pickle=False) as original,np.load(output,allow_pickle=False) as saved:
            expected=.8*(original['base'].astype(np.float64)+original['difference'].astype(np.float64))
            np.testing.assert_array_equal(saved['image'],expected)
            metadata=json.loads(str(saved['report']))
        self.assertEqual(metadata['input_sha256'],before)
        self.assertEqual(metadata['parameters'],{'gain':.8})
        self.assertEqual(hashlib.sha256(source.read_bytes()).hexdigest(),before)

    def test_missing_keys_names_the_required_inputs(self):
        source=self.root/'missing.npz';np.savez(source,base=np.zeros((3,2,2)))
        output=self.root/'new'/'result.npz';run=self.run_cli('screen',source,output)
        self.assertEqual(run.returncode,2)
        self.assertIn('reference, replacement',run.stderr)
        self.assertNotIn('Traceback',run.stderr)
        self.assertFalse(output.parent.exists())

    def test_shape_dtype_and_nonfinite_fail_before_output(self):
        for array,diagnostic in [(np.zeros((2,2,3)),'channel-first'),(np.zeros((3,2,2),dtype=np.uint16),'floating'),(np.full((3,2,2),np.nan),'nonfinite')]:
            with self.subTest(diagnostic=diagnostic):
                source=self.root/(diagnostic+'.npz');np.savez(source,base=array,difference=array)
                output=self.root/(diagnostic+'-result.npz');run=self.run_cli('tone',source,output)
                self.assertEqual(run.returncode,2)
                self.assertIn(diagnostic,run.stderr)
                self.assertNotIn('Traceback',run.stderr)
                self.assertFalse(output.exists())

    def test_memory_budget_stops_before_loading_pixels(self):
        source=self.root/'input.npz';np.savez_compressed(source,base=np.zeros((3,8,8)),difference=np.zeros((3,8,8)))
        with patch('composition.np.load',side_effect=AssertionError('pixels were loaded')):
            with self.assertRaisesRegex(ValueError,'memory-limit-mib'):
                inspect_archive(source,'tone',memory_limit_mib=1)

    def test_screen_exposes_guard_parameter_and_rejects_tone_option(self):
        source=self.root/'screen.npz';base=np.full((3,2,2),.4);reference=np.full_like(base,.1);reference[0,0,0]=1
        np.savez(source,base=base,reference=reference,replacement=np.full_like(base,.2))
        output=self.root/'screen-result.npz';run=self.run_cli('screen',source,output,'--epsilon','0.0001')
        self.assertEqual(run.returncode,0,run.stderr)
        with np.load(output,allow_pickle=False) as saved:
            np.testing.assert_array_equal(saved['image'][:,0,0],base[:,0,0])
        self.assertEqual(json.loads(run.stdout)['guarded_reference_pixels'],1)
        self.assertNotEqual(self.run_cli('screen',source,'--check-only','--gain','.8').returncode,0)

    def test_existing_sample_and_result_are_preserved(self):
        source=self.root/'tone.npz';source.write_bytes(b'keep source')
        self.assertEqual(self.run_cli('sample','tone',source).returncode,2)
        self.assertEqual(source.read_bytes(),b'keep source')
        output=self.root/'output.npz';output.write_bytes(b'keep result')
        self.assertEqual(self.run_cli('tone',source,output).returncode,2)
        self.assertEqual(output.read_bytes(),b'keep result')

    def test_invalid_parameters_and_missing_output_explain_next_action(self):
        source=self.root/'tone.npz';self.run_cli('sample','tone',source)
        for args in [('tone',source),('tone',source,'--check-only','--gain','nan'),('tone',source,'--check-only','--memory-limit-mib','0')]:
            result=self.run_cli(*args)
            self.assertEqual(result.returncode,2)
            self.assertNotIn('Traceback',result.stderr)


if __name__=='__main__':unittest.main()
