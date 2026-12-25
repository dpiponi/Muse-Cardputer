import sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT))
from examples.synthwave.generate import make_score, Instruments
from examples.synthwave.synthwave import SCALE, CHORD_PCS

class SynthwaveTests(unittest.TestCase):
 def test_muse_constraints_and_seed(self):
  a,_=make_score(47,8); b,_=make_score(47,8); c,_=make_score(22,8)
  self.assertEqual(a,b); self.assertNotEqual(a,c)
  notes=[x['melody_midi'] for x in a]
  self.assertTrue(all(x in SCALE for x in notes))
  self.assertTrue(all(0<abs(x-y)<=7 for x,y in zip(notes,notes[1:])))
  for e in a:
   step=e['tick']%8; chord=(e['tick']//8)%4
   if step in (0,4): self.assertIn(e['melody_midi']%12,CHORD_PCS[chord])
   if step==7:self.assertIn(e['melody_midi']%12,CHORD_PCS[(chord+1)%4])
 def test_moodler_instruments_and_independent_pad_voices(self):
  with tempfile.TemporaryDirectory() as d:
   instruments=Instruments(Path(d))
   first=instruments.render(instruments.pads[0],60,True,256)
   second=instruments.render(instruments.pads[1],60,True,256)
   self.assertEqual(list(first),list(second))
   lead=instruments.render(instruments.lead,69,True,256)
   bass=instruments.render(instruments.bass,45,True,256)
   self.assertGreater(max(map(abs,lead)),0.001)
   self.assertGreater(max(map(abs,bass)),0.001)
if __name__=='__main__':unittest.main()
