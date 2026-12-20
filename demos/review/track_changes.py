"""Append stat changes between two data.json builds to changes.json (review site "Recently updated")."""
import json, sys, os, datetime

old_p, new_p, log_p = sys.argv[1:4]
sha = os.environ.get('SHA', 'local')[:7]
info = {
    'sha': os.environ.get('SHA', 'local'),
    'author': os.environ.get('AUTHOR', ''),
    'msg': os.environ.get('MSG', '').strip()[:300],
    'date': os.environ.get('DATE') or datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),
}
old = json.load(open(old_p, encoding='utf-8'))['items'] if os.path.exists(old_p) else {}
new = json.load(open(new_p, encoding='utf-8'))['items']
log = json.load(open(log_p, encoding='utf-8')) if os.path.exists(log_p) else []
seen = {e['id'] for e in log}
out = []
for k in sorted(set(old) | set(new)):
    a, b = old.get(k), new.get(k)
    if a is None:
        diff = [[f, '', v] for f, v in b.get('s', {}).items()]
        kind = 'added'
    elif b is None:
        diff = [[f, v, ''] for f, v in a.get('s', {}).items()]
        kind = 'removed'
    else:
        sa, sb = a.get('s', {}), b.get('s', {})
        diff = [[f, sa.get(f, ''), sb.get(f, '')] for f in sorted(set(sa) | set(sb)) if str(sa.get(f, '')) != str(sb.get(f, ''))]
        if a.get('n') != b.get('n'):
            diff.append(['name', a.get('n', ''), b.get('n', '')])
        if not diff:
            continue
        kind = 'changed'
    eid = f"{sha}-{len(out)}"
    if eid in seen:
        continue
    out.append({'id': eid, 'key': k, 'name': (b or a).get('n', k), 'kind': kind, 'diff': diff, **info})
log.extend(out)
json.dump(log, open(log_p, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(f'{len(out)} changed items logged ({len(log)} total)')
