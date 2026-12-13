from hashlib import sha256
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
import tomllib
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"sky"))
import cli
import setup_ui


class SettingsTest(unittest.TestCase):
    def test_edit(self):
        old = 'latitude = 0 # office\nextra = 3\n[local]\nclock = true\n'
        new = setup_ui.rewrite(old,dict(latitude=-45.2,clock=False))
        self.assertIn("# office",new)
        self.assertEqual(tomllib.loads(new),dict(latitude=-45.2,extra=3,clock=False,local=dict(clock=True)))

    def test_cancel(self):
        with tempfile.TemporaryDirectory() as folder, patch("setup_ui.shutil.which",return_value="gum"), \
             patch("setup_ui.choose",side_effect=["Desktop clock        On","Cancel"]):
            config = Path(folder)/"location.toml"
            with self.assertRaises(KeyboardInterrupt):
                setup_ui.setup(config)
            self.assertFalse(config.exists())

    def test_range(self):
        with patch("setup_ui.ask",side_effect=["nan","95","-32.25"]):
            self.assertEqual(setup_ui.coordinate("Latitude",0,90),-32.25)


class UpdateTest(unittest.TestCase):
    def run_update(self,payload,expected):
        metadata = {"tag_name":"v99.0.0","assets":[{"name":cli.ASSET,"digest":"sha256:"+expected}]}
        with patch("cli.urlopen",side_effect=[io.BytesIO(json.dumps(metadata).encode()),io.BytesIO(payload)]):
            cli.update()

    def test_tamper(self):
        with patch("cli.subprocess.run") as run, self.assertRaisesRegex(ValueError,"checksum"):
            self.run_update(b"altered","0"*64)
        run.assert_not_called()

    def test_verified_upgrade(self):
        stream = io.BytesIO()
        with tarfile.open(fileobj=stream,mode="w:gz") as archive:
            archive.addfile(tarfile.TarInfo("omarchy-hoshimori-theme/install.sh"))
        data = stream.getvalue()
        with patch("cli.subprocess.run") as run:
            self.run_update(data,sha256(data).hexdigest())
        self.assertEqual(run.call_args.args[0][-2:],["--engine-only","--no-setup"])


class InstallTest(unittest.TestCase):
    def test_engine_lifecycle(self):
        with tempfile.TemporaryDirectory() as folder:
            home = Path(folder)
            env = dict(os.environ,HOME=folder,PATH=f"{folder}:{folder}/.local/bin:"+os.environ["PATH"])
            for name,body in (("systemctl",'echo "$@" >> "$HOME/units"'),
                              ("omarchy",'d="$HOME/.config/omarchy/hooks/$3.d"\nmkdir -p "$d"\ncp "$4" "$d/"')):
                exe = home/name
                exe.write_text("#!/bin/bash\nset -eu\n"+body+"\n")
                exe.chmod(0o755)
            def run(*args):
                return subprocess.run(args,cwd=ROOT,env=env,capture_output=True,text=True,check=True)
            run("bash","install.sh","--static")
            theme = home/".config/omarchy/themes/hoshimori/colors.toml"
            original = theme.read_bytes()
            run("bash","install.sh","--engine-only","--no-setup")
            location = home/".config/kasane/location.toml"
            location.write_text(location.read_text()+"\n# keep\n")
            run("bash","install.sh","--engine-only","--no-setup")
            self.assertIn("Moon",run("kasane","status").stdout)
            self.assertIn("Kasane",run("kasane","--version").stdout)
            run("kasane","uninstall","--yes")
            self.assertTrue(location.read_text().endswith("# keep\n"))
            self.assertEqual(original,theme.read_bytes())
            for f in (".local/bin/kasane",".local/share/kasane",".config/systemd/user/kasane.service",
                      ".config/omarchy/hooks/theme-set.d/50-kasane"):
                self.assertFalse((home/f).exists())
