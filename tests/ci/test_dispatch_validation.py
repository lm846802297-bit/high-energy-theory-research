import json, unittest
from ci.validate_dispatch import validate_request
OWNER="lm846802297-bit"; SHA="a"*40; REPO=OWNER+"/three-layer-fick-diffusion"
REG={"owner":OWNER,"repositories":{REPO:{"visibility":"public","allowed_profiles":["python"],"max_timeout_minutes":20}}}
class DispatchTests(unittest.TestCase):
 def test_valid(self):
  self.assertEqual(validate_request("repository_dispatch",{"client_payload":{"repository":REPO,"sha":SHA}},REG)["sha"],SHA)
 def test_unknown_repo(self):
  with self.assertRaises(ValueError): validate_request("repository_dispatch",{"client_payload":{"repository":OWNER+"/unknown","sha":SHA}},REG)
 def test_short_sha(self):
  with self.assertRaises(ValueError): validate_request("repository_dispatch",{"client_payload":{"repository":REPO,"sha":"abc"}},REG)
 def test_private_allowlist(self):
  p=json.dumps([{"repository":OWNER+"/secret","allowed_profiles":["python"],"max_timeout_minutes":20}])
  self.assertEqual(validate_request("repository_dispatch",{"client_payload":{"repository":OWNER+"/secret","sha":SHA}},REG,p)["visibility"],"private")
 def test_manual_private_rejected(self):
  p=json.dumps([{"repository":OWNER+"/secret","allowed_profiles":["python"],"max_timeout_minutes":20}])
  with self.assertRaises(ValueError): validate_request("workflow_dispatch",{"inputs":{"repository":OWNER+"/secret","sha":SHA}},REG,p)
if __name__=="__main__": unittest.main()
