import csv,json,collections,re,sys
D=sys.argv[1]; OUT=sys.argv[2]
def rd(p): return list(csv.reader(open(f'{D}/{p}',encoding='utf-8-sig')))
idx={r['name']:r for r in csv.DictReader(open(f'{D}/stat-rework/data/items_index.csv',encoding='utf-8-sig'))}
rows=rd('balancing.csv'); H=rows[1]; ver=rows[0][0]
def names_of(p): return {r[1] for r in rd(p)[2:] if len(r)>1 and r[1]}
LASER=names_of('lasers.csv'); LIGHT=names_of('flashlights.csv'); BIPOD=names_of('bipods.csv'); OPTIC=names_of('optics.csv')
WEAPONS=[]; cls=None; items=[]
for r in rows[2:]:
    r=r+['']*(len(H)-len(r))
    if r[1] and not r[2]: cls=r[1]; continue
    if not r[2]: continue
    items.append((cls,dict(zip(H,r))))
OLDR=rd('stat-rework/data/source_balancing.csv'); OH=OLDR[1]
OLD={}
for r in OLDR[2:]:
    r=r+['']*(len(OH)-len(r))
    if r[2]: OLD.setdefault(r[2],dict(zip(OH,r)))
OSTATS=['ergonomics','weight','horizontal_recoil','vertical_recoil','magazine_capacity','barrel_deviation','bullet_damage','bullet_velocity','fire_rate','muzzle_loudness','price']
def oldof(n):
    o=OLD.get(n)
    return {k:o[k] for k in OSTATS if o.get(k)} if o else None

WTYPE={'pistol':'Pistols','rifle':'Rifles','shotgun':'Shotguns','smg':'SMGs','launcher':'Launchers','turret':'Other'}
weap={}
for c,r in items:
    if c in WTYPE: weap[r['name']]={'id':r['name'],'name':r['pretty_name'] or r['name'],'type':WTYPE[c]}
# native class reachability from tree.json (stop at rails)
T=json.load(open(f'{D}/stat-rework/data/tree.json',encoding='utf-8'));TC=T['classes'];TA=T['attachments']
STOP={'picatinny','mlok','ak_dovetail_mount'}
nat=collections.defaultdict(set)
natI=collections.defaultdict(set)  # item -> weapons
BAL=collections.defaultdict(list)
for c,r in items: BAL[c].append(r['name'])
MISSING=collections.Counter()
def fits(mt,m):
    if not mt: return True
    a=TA.get(m)
    if not a or not a.get('has_mountable_types'): return True
    return bool(set(mt)&set(a['mountable_types']))
for w,wd in T['weapons'].items():
    if w not in weap: continue
    seen=set();q=[(m['class'],tuple(m.get('mount_type') or ())) for m in wd['map']]
    while q:
        c,mt=q.pop()
        if (c,mt) in seen: continue
        seen.add((c,mt))
        if c in STOP: continue
        mem=TC[c]['members'] if c in TC else BAL.get(c,[])
        if c not in TC: MISSING[c]+=1
        ok=[m for m in mem if fits(mt,m)]
        for m in ok: natI[m].add(w)
        for m in ok:
            for mm in TA.get(m,{}).get('map',[]): q.append((mm['class'],tuple(mm.get('mount_type') or ())))
for c,r in items:
    if r['name'] in natI: nat[c]|=natI[r['name']]

cfam=collections.defaultdict(collections.Counter)
for c,r in items:
    i=idx.get(r['name'])
    if i and i['family'] and i['family']!='weapon': cfam[c][i['family']]+=1
MAN=[(r'^(mk9_|ar9_|magazine_9x19_ar9|hart_)','MK9'),(r'^fristadt_arms_oracle','MK9 M4A1'),
 (r'^(deagle_|magazine_(50ae|44mag|357mag)_deagle|ammo_(357_mag|44_mag|50_action_express)|50_muzzle_device)','PARAGON'),
 (r'^(mp9_|tp9_|magazine_9x19_mp9)','TMP'),(r'^model_213','TT33'),
 (r'^(glock20_|magazine_10mm_glock20|glock_grip|glock_underbarrel)','Glock20'),
 (r'^(glock_mag_13r_45acp_plate)','SCALAR'),(r'^magazine_9x19$','KOSCH SCALAR'),
 (r'^(surefire_mp5|3lug_adapter)','MP5'),(r'^ump_','UMP'),(r'^kf_416','KF416'),(r'^sa58_','SA58'),(r'^r700_','Remington700'),
 (r'^(ar_bolt|moe_old_stock_pad|sling_mount|surefire_handguard_light|m11_eod)','M4A1'),(r'^turret','Turret'),(r'^(p320_|sig_sauer_p320)','P320'),(r'^(p226_|sic_p_series)','P226'),(r'^kosch','KOSCH'),(r'^(magazine_.*kosch|magazine_extensions?_.*kosch|magazine_plate_.*kosch)','KOSCH'),(r'^rpg','RPG7')]
EXTRA={'TMP':{'ammo_9x19'},'Glock20':{'ammo_10mm','10mm_muzzle_device'}}
GUESS=set()
def wfor(c,n=None):
    ws=set(natI[n]) if n in natI else set(nat.get(c,set()))
    for p,w in MAN:
        if re.search(p,c or ''): ws|=set(w.split()); GUESS.add(c)
    for w,cs in EXTRA.items():
        if c in cs: ws.add(w)
    if c and c.startswith('glock_') and not c.startswith(('glock_17','glock_mag')) and 'KOSCH' in ws: ws.add('Glock20'); GUESS.add(c)
    return ws
def fam_guess(c,name,cat):
    s=(c or '')+' '+name
    for k,f in [('ammo_','ammo'),('magazine','magazine'),('_mag','magazine'),('extension','magazine'),('barrel','barrel'),('suppressor','muzzle'),('muzzle','muzzle'),
      ('stock','stock'),('pad','stock'),('handguard','handguard'),('rail','handguard'),('receiver','receiver'),('frame','receiver'),('slide_release','internals'),('slide','receiver'),
      ('irons','iron_sight'),('sight','iron_sight'),('grip','pistol_grip'),('knife','bayonet'),('flashlight','tactical'),('light','tactical')]:
        if k in s: return f
    return 'internals' if re.search('trigger|bolt|hammer|safety|release|selector|piston|spring|charging|misc|dust_cover',s) else 'misc'
RAILCLS={'picatinny','mlok','ak_dovetail_mount'}
STATS=['handling','stability','reload_time','weight','horizontal_recoil','vertical_recoil','magazine_capacity','barrel_deviation','bullet_damage','bullet_velocity','fire_rate','muzzle_loudness','price']
SEC={'handguard':'Handguards','magazine':'Magazines','barrel':'Barrels','stock':'Stocks','receiver':'Receivers',
 'mag_control':'Magazine controls','muzzle':'Muzzle devices','pistol_grip':'Pistol grips','iron_sight':'Iron sights',
 'internals':'Internals & controls','optic':'Gun-specific optics & mounts','foregrip':'Other','tactical':'Other','misc':'Other','bayonet':'Other'}
out_items=[]; rail=[]; ammo=[]
for c,r in items:
    n=r['name']
    if c in WTYPE or c in ('wearable','throwable','placer'): 
        if c in WTYPE: weap[n]['stats']={k:r[k] for k in STATS if r.get(k)}; weap[n]['old']=oldof(n)
        continue
    i=idx.get(n,{})
    fam=i.get('family') or (cfam[c].most_common(1)[0][0] if cfam.get(c) else fam_guess(c,n,''))
    cat=i.get('category','')
    ws=sorted(wfor(c,n))
    it={'k':n,'n':r['pretty_name'] or n,'c':c,'cat':cat,'s':{k:r[k] for k in STATS if r.get(k)},'o':oldof(n)}
    if fam=='ammo' or (c or '').startswith('ammo_') or c in('rpg7_warhead',):
        it['cal']=c; it['w']=ws; ammo.append(it); continue
    universal = c in STOP or not ws
    if universal:
        if n in BIPOD or 'Bipod' in cat or cat=='Legs' or 'bipod' in n: sub='Bipods'
        elif n in LASER or 'Laser' in cat or 'Combo' in cat: sub='Lasers'
        elif n in LIGHT or 'Light' in cat or 'Flashlight' in cat: sub='Flashlights'
        elif c=='ak_dovetail_mount' or 'ovetail' in cat or 'dovetail' in n: sub='Dovetail'
        elif fam=='foregrip' or 'grip' in n or 'Grip' in cat: sub='Grips'
        elif n in OPTIC and fam=='optic': sub='Optics'
        elif fam=='optic': sub='Optic mounts & accessories'
        elif fam=='iron_sight' or 'sight' in c: sub='Backup iron sights'
        elif fam=='handguard' or 'xtm' in c or 'omm' in c: sub='Rail panels & handstops'
        else: sub='Other rail parts'
        it['sec']=sub; it['w']=ws; rail.append(it); continue
    it['sec']=SEC.get(fam,'Other'); it['w']=ws; out_items.append(it)
# per gun
order=['Weapon base','Handguards','Magazines','Barrels','Stocks','Receivers','Other','Muzzle devices','Pistol grips','Iron sights','Magazine controls','Internals & controls','Gun-specific optics & mounts']
guns=[]
for wid,w in weap.items():
    secs=collections.OrderedDict((s,[]) for s in order)
    secs['Weapon base']=[{'k':'gun:'+wid+':base','n':w['name']+' base stats','c':'weapon row','s':w.get('stats',{}),'o':w.get('old')},
        {'k':'gun:'+wid+':default','n':'Default build feel (handling, stability, recoil)','c':'check','s':{}},
        {'k':'gun:'+wid+':progression','n':'Unlock level and price','c':'check','s':{}}]
    for it in out_items:
        if wid in it['w']: secs[it['sec']].append(it['k'])
    for s in secs:
        if s!='Weapon base': secs[s]=sorted(secs[s],key=lambda k:k)
    guns.append({'id':wid,'name':w['name'],'type':w['type'],'base':secs['Weapon base'],'secs':{s:v for s,v in secs.items() if s!='Weapon base' and v}})
unmapped=[it['k'] for it in out_items if not it['w']]
GUESSED=[k for k in (it['k'] for it in out_items) if False]
allitems={it['k']:{x:it[x] for x in ('n','c','cat','s','w','o') if it.get(x)} for it in out_items+rail+ammo}
for g in guns:
    for b in g['base']: allitems[b['k']]={k:b[k] for k in ('n','c','s','o') if b.get(k)}
    g['base']=[b['k'] for b in g['base']]
railsecs=collections.OrderedDict()
for s in ['Grips','Lasers','Flashlights','Bipods','Optics','Optic mounts & accessories','Dovetail','Backup iron sights','Rail panels & handstops','Other rail parts']:
    railsecs[s]=sorted([i['k'] for i in rail if i['sec']==s],key=lambda k:allitems[k]['n'].lower())
CALN={}
ammosecs=collections.OrderedDict()
for it in sorted(ammo,key=lambda i:(i['cal'],i['n'].lower())):
    ammosecs.setdefault(it['cal'],[]).append(it['k'])
data={'version':ver,'guns':guns,'rail':railsecs,'ammo':ammosecs,'items':allitems,'unmapped':unmapped,'guess':sorted(GUESS)}
json.dump(data,open(OUT,'w',encoding='utf-8'),separators=(',',':'),ensure_ascii=False)
print(len(guns),len(out_items),len(rail),len(ammo),'unmapped',len(unmapped),unmapped[:30])
for s,v in railsecs.items(): print(s,len(v))
for g in guns: print(g['id'],{s:len(v) for s,v in g['secs'].items()})
print({k:len(v) for k,v in ammosecs.items()})
