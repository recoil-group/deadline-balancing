"""Build the review site's changes.json from git history, so nothing has to be committed back to main.

changes.json in the repo is a frozen baseline. Every first-parent commit after the last commit that touched it,
and that touches the sheet data, is rebuilt with the current build_items.py and diffed against the commit before it
(track_changes.py), in order. Usage: history_changes.py <repo> <out changes.json> [--base <commit>]
"""
import json, os, subprocess, sys, tempfile, shutil

repo, out = sys.argv[1], sys.argv[2]
here = os.path.dirname(os.path.abspath(__file__))
DATA = ['balancing.csv', 'lasers.csv', 'flashlights.csv', 'bipods.csv', 'optics.csv', 'data', 'stat-rework/data']
LOG = 'demos/review/changes.json'

def git(*a):
    return subprocess.run(['git', '-C', repo, *a], check=True, capture_output=True, text=True).stdout

base = sys.argv[sys.argv.index('--base') + 1] if '--base' in sys.argv else git('log', '-1', '--format=%H', '--', LOG).strip()
# with --base (testing), start from an empty log; otherwise from the baseline committed in the repo
log = [] if '--base' in sys.argv else json.load(open(os.path.join(repo, LOG), encoding='utf-8'))
tmp = tempfile.mkdtemp()
json.dump(log, open(out, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

def build(rev, dest):
    d = os.path.join(tmp, 'tree')
    shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    have = [p for p in DATA if git('ls-tree', '--name-only', rev, p).strip()]
    arch = subprocess.run(['git', '-C', repo, 'archive', rev, *have], check=True, capture_output=True).stdout
    subprocess.run(['tar', '-x', '-C', d], input=arch, check=True)
    # commits before the move keep these files in stat-rework/data
    if not os.path.isdir(os.path.join(d, 'data')):
        os.rename(os.path.join(d, 'stat-rework', 'data'), os.path.join(d, 'data'))
    subprocess.run([sys.executable, '-I', os.path.join(here, 'build_items.py'), d, dest], check=True, capture_output=True)

prev = os.path.join(tmp, 'prev.json'); cur = os.path.join(tmp, 'cur.json')
build(base, prev)
commits = git('rev-list', '--reverse', '--first-parent', f'{base}..HEAD').split()
n = 0
for c in commits:
    touched = git('diff', '--name-only', f'{c}^1', c, '--', *DATA).strip()
    if not touched:
        continue
    build(c, cur)
    author, date, msg = git('show', '-s', '--format=%an%x00%aI%x00%B', c).split('\x00', 2)
    env = {**os.environ, 'SHA': c, 'AUTHOR': author, 'DATE': date, 'MSG': msg}
    r = subprocess.run([sys.executable, '-I', os.path.join(here, 'track_changes.py'), prev, cur, out], env=env, check=True, capture_output=True, text=True)
    print(c[:7], r.stdout.strip())
    os.replace(cur, prev); n += 1
print(f'{n} sheet commits since {base[:7]}')
shutil.rmtree(tmp, ignore_errors=True)
