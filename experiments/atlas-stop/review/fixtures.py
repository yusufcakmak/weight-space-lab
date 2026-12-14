"""Recreate only synthetic inputs in an empty temporary directory."""
from pathlib import Path
from tempfile import TemporaryDirectory
import shutil, sys, subprocess
experiments=Path(__file__).resolve().parents[2]
with TemporaryDirectory() as tmp:
    for name in ('atlas-loop','atlas-stop','atlas-bias'):
        src=experiments/name
        dst=Path(tmp)/name
        dst.mkdir()
        shutil.copyfile(src/'prepare.py',dst/'prepare.py')
        subprocess.run([sys.executable,'-B',str(dst/'prepare.py')],cwd=dst,check=True)
        for f in ('prompts.json','key.json','training.json'):
            assert (dst/f).read_bytes()==(src/f).read_bytes(),(name,f)
        print(name,'prompts, keys and training data identical')
