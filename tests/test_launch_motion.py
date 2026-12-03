import json,re,shutil,subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/"scripts"));import launch_motion

class LaunchMotionTests(unittest.TestCase):
 def test_three_manifests_validate(self):
  files=list((ROOT/"examples").glob("*.json"));self.assertEqual(len(files),3)
  for f in files:launch_motion.validate(json.loads(f.read_text()))
 def test_rejects_odd_dimensions_and_invalid_accent(self):
  d=json.loads((ROOT/"examples/vertical-launch.json").read_text());d["width"]=721
  with self.assertRaises(ValueError):launch_motion.validate(d)
  d=json.loads((ROOT/"examples/vertical-launch.json").read_text());d["scenes"][0]["accent"]="#GGGGGG"
  with self.assertRaises(ValueError):launch_motion.validate(d)
 def test_rejects_excessive_total_duration_and_scene_count(self):
  data={"fps":24,"scenes":[{"title":f"Scene {i}","caption":"A short caption","duration":10} for i in range(4)]}
  with self.assertRaisesRegex(ValueError,"30 seconds"):launch_motion.validate(data)
  data={"scenes":[{"title":f"Scene {i}","caption":"Short"} for i in range(31)]}
  with self.assertRaisesRegex(ValueError,"30 scenes"):launch_motion.validate(data)
 def test_cli_validate(self):
  r=subprocess.run([sys.executable,str(ROOT/"scripts/launch_motion.py"),"validate",str(ROOT/"examples/square-social.json")],capture_output=True,text=True)
  self.assertEqual(r.returncode,0,r.stdout+r.stderr);self.assertIn("720x720",r.stdout)
 def test_browser_preview_is_local_and_js_parses(self):
  page=(ROOT/"demo/index.html").read_text();self.assertIn("MediaRecorder",page);self.assertNotRegex(page,r"https?://|<script[^>]+src=")
  script=re.findall(r"<script>(.*?)</script>",page,re.S);self.assertEqual(len(script),1)
  js=ROOT/"demo/_syntax_check.js";js.write_text(script[0])
  try:r=subprocess.run(["node","--check",str(js)],capture_output=True,text=True);self.assertEqual(r.returncode,0,r.stderr)
  finally:js.unlink(missing_ok=True)
 @unittest.skipUnless(shutil.which("ffmpeg"),"ffmpeg not installed")
 def test_renders_playable_short_mp4(self):
  d=json.loads((ROOT/"examples/square-social.json").read_text());d["width"]=320;d["height"]=320;d["fps"]=4
  for s in d["scenes"] : s["duration"]=.5
  with tempfile.TemporaryDirectory() as tmp:
   out=Path(tmp)/"proof.mp4";result=launch_motion.render(d,out,"proof")
   self.assertTrue(out.is_file());self.assertGreater(out.stat().st_size,1000);self.assertEqual(result["frames"],6)
   probe=subprocess.run(["ffprobe","-v","error","-show_entries","format=format_name,duration","-of","json",str(out)],capture_output=True,text=True)
   self.assertEqual(probe.returncode,0,probe.stderr);self.assertIn("mp4",probe.stdout);self.assertIn('"duration"',probe.stdout)

if __name__=="__main__":unittest.main()
