"""Replay both original HTML renderers against freshly calculated inputs.

Run from any directory with Python 3.12 and lxml installed. Temporary files
isolate the paths assumed by the original historical scripts.
"""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

import fingerprint as f

ROOT = Path(__file__).resolve().parent
opts = argparse.ArgumentParser(description=__doc__)
opts.add_argument('--anime', type=Path, help="Optional historical Anime.txt")
opts.add_argument('--out', type=Path, default=Path('replay-results'))
args = opts.parse_args()
source = f.parse_database(args.anime) if args.anime else f.SNAPSHOT
if source != f.SNAPSHOT:
    sys.exit("The archived wording is tied to one dataset. Run fingerprint.py separately on other inputs.")
out = args.out.resolve()
out.mkdir(parents=True, exist_ok=True)
f.initialize(source)
def list_from_order(tests):
    return [tests[s["id"]] for s in f.data]
with tempfile.TemporaryDirectory() as folder:
    work = Path(folder) / 'original'
    shutil.copytree(ROOT / 'original', work)

    def dump(name, value):
        (work / name).write_text(json.dumps(value, ensure_ascii=False), encoding='utf-8')

    def run(*args):
        return subprocess.run([sys.executable, '-X', 'utf8', '-B', *args], check=True,
                              cwd=work, stdout=subprocess.PIPE, text=True)

    # These two historical filenames also used to carry repository classifications.
    # The two reviews only need the parsed metadata. Do not feed them old answers.
    dump('old.json', source)
    dump('extra.json', source)
    run('-c', 'from calc import *; json.dump([dict(r,**calc(r["scores"])) for r in rows],open("results.json","w"))')
    run('-c', 'import study; study.robust()')
    run('checks2.py')
    run('-c', '''
from dec31 import *
bundle = {"lengths": {k:runset(k) for k in ["12%","8% / 2","8%","2 eps","1 ep"]},
          "baseline":base(),"draft":{i:original(i) for i in order},
          "traits":{i:sorted(newtraits(i)) for i in order},
          "quiet":runset(quiet=True,cut=False,neg=False,edge=0,priority=0),
          "restored":runset(quiet=False,cut=True,neg=False,edge=0,priority=0)}
json.dump(bundle,open("unrounded.json","w"))
''')
    fresh = {"lengths": {k:f.review3(k) for k in f.LENGTHS},
             "baseline":f.base(),"draft":{i:f.original(i) for i in f.order},
             "traits":{i:sorted(f.newtraits(i, revised=False)) for i in f.order},
             "quiet":f.review3(quiet=True,cut=False,neg=False,edge=0,priority=0),
             "restored":f.review3(quiet=False,cut=True,neg=False,edge=0,priority=0)}
    # JSON normalizes tuples/lists and integer mapping keys. Key order is retained.
    checks = {"unrounded_and_order": json.dumps(fresh) == (work / 'unrounded.json').read_text(),
              "sensitivity": list_from_order(f.sensitivity()) == json.loads((work/'rob2.json').read_text())}
    run('answers31.py')
    # Bypass the PDF-only font setup. The Review 2 web renderer shares its page
    # descriptions with the PDF. It also borrows the previous report's stylesheet.
    shared = (work / 'review3.py').read_text(encoding='utf-8')
    body = shared[shared.index("rob=json.load"):shared.index("def render(key,")]
    (work / 'review3.py').write_text("from comments import *\nfrom completeweb import table,chart\nimport re, lxml.html as html\n" + body,encoding="utf-8")
    css = (work / 'base.css').read_text(encoding='utf-8')
    (work / 'Fingerprint-by-Show-Complete.html').write_text('<style>'+css+'</style>',encoding='utf-8')
    run('web3.py')
    for number in [2, 3]:
        name = f'Fingerprint-Review-{number}.html'
        content = (work/name).read_bytes().replace(b'\r\n', b'\n')
        checks[name] = content == (ROOT/'reference'/name).read_bytes().replace(b'\r\n', b'\n')
        (out/name).write_bytes(content)
    print(json.dumps(checks, indent=2))
    f.write_json(out/'replay.json',checks)
    if not all(checks.values()):
        sys.exit(1)
