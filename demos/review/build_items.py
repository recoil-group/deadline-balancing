import csv,json,collections,re,sys
D=sys.argv[1]; OUT=sys.argv[2]
def rd(p): return list(csv.reader(open(f'{D}/{p}',encoding='utf-8-sig')))
idx={r['name']:r for r in csv.DictReader(open(f'{D}/stat-rework/data/items_index.csv',encoding='utf-8-sig'))}
# renamed items keep their old name in items_index/tree.json/source_balancing: look them up by old name too
REN={}
try:
    for r in csv.DictReader(open(f'{D}/renames.csv',encoding='utf-8-sig')):
        if r.get('old_name') and r.get('new_name'): REN.setdefault(r['new_name'],[]).append(r['old_name'])
except FileNotFoundError: pass
def aka(n):
    seen=[n]; q=[n]
    while q:
        for o in REN.get(q.pop(),[]):
            if o not in seen: seen.append(o); q.append(o)
    return seen
def lookup(d,n,dflt=None):
    for a in aka(n):
        if a in d: return d[a]
    return dflt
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
    o=lookup(OLD,n)
    return {k:o[k] for k in OSTATS if o.get(k)} if o else None

WTYPE={'pistol':'Pistols','rifle':'Rifles','shotgun':'Shotguns','smg':'SMGs','launcher':'Launchers','turret':'Other'}
weap={}
DROPW={'Turret'}  # unused content (Tezu 2026-12-20): handheld turret is not reviewed
HIDEW={'Glock20'}  # not a valid weapon (Tezu 2026-12-20): no gun page, but its parts stay in review
DROPC={'theoretical_barrel'}  # the turret's placeholder barrel
for c,r in items:
    if c in WTYPE and r['name'] not in DROPW|HIDEW: weap[r['name']]={'id':r['name'],'name':r['pretty_name'] or r['name'],'type':WTYPE[c]}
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
    if lookup(natI,r['name']): nat[c]|=lookup(natI,r['name'])

cfam=collections.defaultdict(collections.Counter)
for c,r in items:
    i=lookup(idx,r['name'])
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
    ws=set(lookup(natI,n)) if lookup(natI,n) else set(nat.get(c,set()))
    for p,w in MAN:
        if re.search(p,c or ''): ws|=set(w.split()); GUESS.add(c)
    for w,cs in EXTRA.items():
        if c in cs: ws.add(w)
    if c and c.startswith('glock_') and not c.startswith(('glock_17','glock_mag')) and 'KOSCH' in ws: ws.add('Glock20'); GUESS.add(c)
    return ws
# parts missing from items_index: clear name words beat the class majority / loose class-name guess
def fam_strong(n):
    for k,f in [('mag_release','mag_control'),('recoil_spring','internals'),('slide_spring','internals'),('upper_receiver','receiver'),('lower_receiver','receiver'),
      ('foregrip','foregrip'),('ironsight','iron_sight'),('front_sight','iron_sight'),('rear_sight','iron_sight'),('drd_mount','optic')]:
        if k in n: return f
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
        if n in weap: weap[n]['stats']={k:r[k] for k in STATS if r.get(k)}; weap[n]['old']=oldof(n)
        continue
    if c in DROPC: continue
    raw=wfor(c,n)
    if raw and raw<=DROPW: continue  # parts that only fit a dropped weapon
    i=lookup(idx,n,{})
    fam=i.get('family') or fam_strong(n) or (cfam[c].most_common(1)[0][0] if cfam.get(c) else fam_guess(c,n,''))
    cat=i.get('category','')
    ws=sorted(raw&set(weap))
    it={'k':n,'n':r['pretty_name'] or n,'c':c,'cat':cat,'s':{k:r[k] for k in STATS if r.get(k)},'o':oldof(n)}
    if fam=='ammo' or (c or '').startswith('ammo_') or c in('rpg7_warhead',):
        it['cal']=c; it['w']=ws; ammo.append(it); continue
    universal = c in STOP or (not ws and not raw&HIDEW)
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
# shared parts: suppressors and thread adapters always, everything else when it fits 2+ guns
def muzkind(it):
    n=it['k'].lower();cat=(it.get('cat') or '').lower()
    if 'thread adapter' in cat or 'thread_adapter' in n or cat=='muzzle adapter' or 'adapter_module' in n or 'supp_adapter' in n: return 'Thread adapters'
    if 'mount' in cat or 'shield' in n: return None
    if ('suppressor' in cat and 'flash' not in cat) or ('suppressor' in n and not re.search('flash_?suppressor|flashsuppressor',n)): return 'Suppressors'
    return None
CALRX=[(r'5\.56|556|_223|223cb|stanag','5.56×45mm'),(r'5\.45|545|ak74|ak12|aks74','5.45×39mm'),(r'5\.8x42|qbz95','5.8×42mm'),(r'7\.62x39|akm|sr47|ak47','7.62×39mm'),
 (r'7\.62x54|mosin','7.62×54mmR'),(r'7\.62x51|\.308|_308|762|\.338|ar10|scar_h|srd762','7.62×51mm / .308'),(r'10mm','10mm Auto'),(r'40sw|40sv','.40 S&W'),(r'45acp|omega45|osprey45|umk45|\.45','.45 ACP'),
 (r'50ae|50_muzzle|bers','.50 AE'),(r'9x18|_pm_','9×18mm'),(r'9x19|9mm|_9_|naughty_9|srd9|alpha9|osprey9|mp9|mp5|vityaz|obsidian','9×19mm'),(r'ak_barrel_end','AK 5.45 / 7.62×39')]
def calof(it):
    for src in (it['c'] or '',it['k']):
        for rx,lab in CALRX:
            if re.search(rx,src.lower()): return lab
    return None
PLAT=[('AR-15',{'M4A1','KF416','MK9'}),('AK',{'AK12','AK308','AK_762','AK_545','AK_545_Carbine','AK_9'}),('MK-16/17',{'SCARL','SCARH','SCAR47'}),
 ('KF roller (KG-31, MPi-54)',{'G3','MP5'}),('KOSCH',{'KOSCH','Glock20'}),('Sic P-series',{'P226','P320'}),('Pump shotguns',{'Remington870','MP133'})]
def platlabel(ws):
    out=[];left=set(ws)
    for lab,gs in PLAT:
        if left&gs: out.append(lab);left-=gs
    out+=sorted(weap[w]['name'] for w in left)
    return ' + '.join(out) if len(out)<=4 else 'Cross-platform (5+ gun families)'
SHORDER=['Suppressors','Muzzle devices','Thread adapters','Handguards','Magazines','Barrels','Stocks','Receivers','Pistol grips','Iron sights','Magazine controls','Internals & controls','Gun-specific optics & mounts','Other','No current gun']
SHNAME={'No current gun':'Parts with no current gun','Other':'Other shared parts','Gun-specific optics & mounts':'Shared optics & mounts','Suppressors':'Suppressors','Thread adapters':'Thread adapters'}
shared=collections.defaultdict(lambda:collections.defaultdict(list))
for it in out_items:
    mk=muzkind(it) if it['sec'] in('Muzzle devices','Barrels','Other','Gun-specific optics & mounts') else None
    if mk: it['shsec']=mk
    elif len(it['w'])>=2: it['shsec']=it['sec']
    elif not it['w']: it['shsec']='No current gun'
    else: continue
    sec=it['shsec']
    if sec in('Suppressors','Muzzle devices','Thread adapters'): grp=calof(it)
    elif sec=='No current gun': grp=it['sec']
    else: grp=platlabel(it['w'])
    it['grp']=grp
# muzzle items with no caliber in the name: borrow the caliber most common among muzzle parts with the same guns
bys=collections.defaultdict(collections.Counter)
for it in out_items:
    if it.get('shsec') in('Suppressors','Muzzle devices','Thread adapters') and it['grp']: bys[tuple(it['w'])][it['grp']]+=1
for it in out_items:
    if 'shsec' not in it: continue
    if it['grp'] is None:
        cc=bys.get(tuple(it['w']))
        it['grp']=cc.most_common(1)[0][0] if cc else 'Other calibers'
    shared[it['shsec']][it['grp']].append(it['k'])
CALORDER=['9×18mm','9×19mm','.45 ACP','.40 S&W','10mm Auto','.50 AE','5.56×45mm','5.45×39mm','AK 5.45 / 7.62×39','5.8×42mm','7.62×39mm','7.62×51mm / .308','7.62×54mmR']
sharedsecs=[]
for sec in SHORDER:
    if sec not in shared: continue
    g=shared[sec]
    if sec in('Suppressors','Muzzle devices','Thread adapters'): keys=sorted(g,key=lambda x:(CALORDER.index(x) if x in CALORDER else 99,x))
    else: keys=sorted(g,key=lambda x:(-len(g[x]),x))
    sharedsecs.append({'id':'shared-'+re.sub('[^a-z0-9]+','-',sec.lower()).strip('-'),'name':SHNAME.get(sec,'Shared '+sec.lower()),
        'groups':[[k,sorted(g[k],key=lambda i:i)] for k in keys]})
SECID={s['name']:s['id'] for s in sharedsecs}
# per gun
order=['Weapon base','Handguards','Magazines','Barrels','Stocks','Receivers','Other','Muzzle devices','Pistol grips','Iron sights','Magazine controls','Internals & controls','Gun-specific optics & mounts']
guns=[]
for wid,w in weap.items():
    secs=collections.OrderedDict((s,[]) for s in order)
    secs['Weapon base']=[{'k':'gun:'+wid+':base','n':w['name']+' base stats','c':'weapon row','s':w.get('stats',{}),'o':w.get('old')},
        {'k':'gun:'+wid+':default','n':'Default build feel (handling, stability, recoil)','c':'check','s':{}},
        {'k':'gun:'+wid+':progression','n':'Unlock level and price','c':'check','s':{}}]
    shc=collections.Counter()
    for it in out_items:
        if wid not in it['w']: continue
        if 'shsec' in it: shc[it['shsec']]+=1
        else: secs[it['sec']].append(it['k'])
    for s in secs:
        if s!='Weapon base': secs[s]=sorted(secs[s],key=lambda k:k)
    guns.append({'id':wid,'name':w['name'],'type':w['type'],'base':secs['Weapon base'],'secs':{s:v for s,v in secs.items() if s!='Weapon base' and v},
        'shared':[[next(x['id'] for x in sharedsecs if x['name']==SHNAME.get(k,'Shared '+k.lower())),SHNAME.get(k,'Shared '+k.lower()),n] for k,n in sorted(shc.items(),key=lambda x:SHORDER.index(x[0]))]})
unmapped=[it['k'] for it in out_items if not it['w'] and 'shsec' not in it]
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
data={'version':ver,'guns':guns,'shared':sharedsecs,'rail':railsecs,'ammo':ammosecs,'items':allitems,'unmapped':unmapped,'guess':sorted(GUESS)}
json.dump(data,open(OUT,'w',encoding='utf-8'),separators=(',',':'),ensure_ascii=False)
print(len(guns),len(out_items),len(rail),len(ammo),'unmapped',len(unmapped),unmapped[:30])
for s,v in railsecs.items(): print(s,len(v))
for g in guns: print(g['id'],{s:len(v) for s,v in g['secs'].items()})
print({k:len(v) for k,v in ammosecs.items()})
for x in sharedsecs: print(x['name'],[(g,len(k)) for g,k in x['groups']])
