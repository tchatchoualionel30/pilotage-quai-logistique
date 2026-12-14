"""Arrêté de quai. L'identifiant de scan et la première expédition sont conservés."""
from collections import defaultdict, Counter
from datetime import datetime, timedelta
from pathlib import Path
from statistics import median
import csv
import math
import random

from openpyxl import load_workbook
from support import setup, report, save, read, tests

CUTOFF = datetime(2026,12,21,8)
START = CUTOFF.replace(hour=0)-timedelta(days=20)
SITES = ['Cergy', 'Osny']
FILES = ('orders.csv','scans.csv','labour.xlsx','shifts.csv')


def day(ts):
    return (ts-timedelta(hours=4)).date().isoformat()


def allocate(backlog, speed, hours):
    if min(backlog, speed, hours)<0:
        raise ValueError('Les capacités doivent être positives.')
    return max(0,backlog-math.floor(speed*hours))


def generate():
    rng = random.Random(42)
    orders, scans, hours = [], [], []
    for d in range(21):
        current=START+timedelta(days=d)
        date=current.date().isoformat()
        planned=Counter()
        for j in range(100 if d==20 else 95):
            mid = d<20 and j%4 in (2,3)
            site=SITES[j%2]
            wave='Nuit' if mid else 'Matin'
            due=current+timedelta(hours=26 if mid else 7,minutes=15 if mid else j%4*10)
            code=f'OT{len(orders)+1:04}'
            late = d==20 and j in [0,2,4,6,8,1,3,5]
            waiting = d==20 and j in [10,11,12]
            future = d==20 and j in [13,14,15,16]
            if future:
                due+=timedelta(hours=2)
            lines=(5 if site=='Cergy' else 4) if late else rng.randint(2,12)
            orders.append(dict(commande=code,jour=date,creneau=wave,sla=due.isoformat(),
                               site=site,lignes=lines))
            dock='Q'+str(1+j%4)
            def scan(status,ts):
                scans.append(dict(event_id=f'S{len(scans)+1:05}',commande=code,ts=ts.isoformat(),
                                  statut=status,quai=dock))
            scan('Affectée',due-timedelta(hours=2,minutes=30))
            if late or future:
                continue
            planned[site,wave]+=lines
            scan('Préparée',due-timedelta(minutes=40))
            if waiting:
                continue
            dispatch=due+timedelta(minutes=(-15 if j==0 else rng.randint(-24,14)))
            scan('Expédiée',dispatch)
            if j==0:
                scan('Expédiée',due+timedelta(minutes=18))
        for (site,wave),count in sorted(planned.items()):
            speed=(10 if site=='Cergy' else 12)+((d%5)-2 if d<20 else 0)
            hours.append(dict(site=site,equipe=wave,date=date,heures_realisees=round(count/speed,3),
                              heures_restantes=(4 if site=='Cergy' else 3) if d==20 else 0))
    scans.append(dict(scans[0]))
    scans.append(dict(scans[1],event_id='S-99',commande='OT-000'))
    scans.append(dict(scans[1],event_id='S-98',ts='invalide'))
    rng.shuffle(scans)
    save('data/orders.csv',orders)
    save('data/scans.csv',scans)
    save('data/shifts.csv',[dict(equipe='Matin',debut='04:00',fin='12:00'),
                            dict(equipe='Nuit',debut='22:00',fin='04:00')])
    save('data/labour_controle.csv',hours)
    return hours


def read_labour(path):
    book=load_workbook(path,read_only=True,data_only=True)
    records=[]
    try:
        for site,shift,iso,spent,left in book['Heures'].iter_rows(min_row=6,min_col=2,max_col=6,values_only=True):
            records.append(dict(site=site,equipe=shift,date=iso.date().isoformat(),
                                heures_realisees=float(spent),heures_restantes=float(left)))
    finally:
        book.close()
    return records


def collect(folder=Path('data')):
    for file in FILES:
        if not (folder/file).is_file():
            raise FileNotFoundError(f'Lot incomplet, fichier requis absent : {file}')
    return read(folder/'orders.csv'),read(folder/'scans.csv'),read_labour(folder/'labour.xlsx'),read(folder/'shifts.csv')


def reconcile(orders, scans, hours, shifts):
    known = {r['commande']:r for r in orders}
    if len(known)!=len(orders):
        raise ValueError('Identifiants de commande en double')
    events=defaultdict(list)
    rejected, seen = [], set()
    for r in scans:
        reason=''
        if r['event_id'] in seen:
            reason='Doublon'
        elif r['commande'] not in known:
            reason='Commande absente'
        else:
            try:
                ts=datetime.fromisoformat(r['ts'])
                if ts>CUTOFF:
                    reason='Hors arrêté'
                elif r['statut'] not in ('Affectée','Préparée','Expédiée'):
                    reason='Statut inconnu'
            except ValueError:
                reason='Horodatage invalide'
        seen.add(r['event_id'])
        if reason:
            rejected.append(dict(**r,motif=reason))
        else:
            events[r['commande']].append(r)
    days = {}
    for h in hours:
        k=(h['site'],h['equipe'],h['date'])
        if k in days or h['equipe'] not in {s['equipe'] for s in shifts}:
            raise ValueError("Équipe absente ou double saisie d'heures")
        days[k]=dict(**h,commandes=0,expediees=0,ponctuelles=0,dues=0,
                     preparees=0,restantes=0,retard=0)
    detail=[]
    for cid,r in known.items():
        ordered=sorted(events[cid],key=lambda s:(s['ts'],s['event_id']))
        last=ordered[-1] if ordered else dict(statut='Sans scan',quai='À affecter',ts='')
        first=next((x['ts'] for x in ordered if x['statut']=='Expédiée'),'')
        ready=any(x['statut'] in ('Préparée','Expédiée') for x in ordered)
        deadline=r['sla']
        due=bool(deadline and deadline<=CUTOFF.isoformat() and not first)
        ontime=bool(first and deadline and first<=deadline)
        qty=int(r['lignes'])
        # Le jour d'affectation de la vague reste stable pour les départs tardifs.
        totals=days[r['site'],r['creneau'],r['jour']]
        totals['commandes']+=1
        totals['expediees']+=int(bool(first and deadline))
        totals['ponctuelles']+=int(ontime)
        totals['dues']+=int(due)
        totals['preparees']+=qty*ready
        totals['restantes']+=qty*(not ready)
        totals['retard']+=qty*(not ready and due)
        action=('Terminée' if first else 'Charger' if ready else 'Préparer')
        who='Chef de quai' if ready else 'Équipe de préparation'
        detail.append(dict(**r,quai=last['quai'],dernier_statut=last['statut'],dernier_scan=last['ts'],
                           premier_depart=first,ponctuel=int(ontime) if first and deadline else '',
                           jour_depart=day(datetime.fromisoformat(first)) if first else '',
                           due=int(due),reste=qty*(not ready),retard=qty*(not ready and due),
                           action=action,responsable=who if not first else ''))
    for t in days.values():
        prior=[v['preparees']/v['heures_realisees'] for v in days.values()
               if (v['site'],v['equipe'])==(t['site'],t['equipe']) and v['date']<t['date']
               and v['heures_realisees']>0]
        speed=round(median(prior),1) if prior else None
        t['cadence']=speed
        t['capacite']=math.floor(speed*t['heures_restantes']) if speed is not None else None
    status=dict(brut=len(scans),acceptes=sum(map(len,events.values())),
                doublons=sum(r['motif']=='Doublon' for r in rejected),
                autres=sum(r['motif']!='Doublon' for r in rejected))
    if status['brut']!=sum(list(status.values())[1:]):
        raise ValueError('Rapprochement impossible')
    return list(days.values()),detail,rejected,status


def main():
    setup()
    expected=generate()
    source=collect()
    if source[2]!=expected:
        raise ValueError('Les heures du classeur ne correspondent pas au jeu simulé')
    days,detail,rejected,status=reconcile(*source)
    active=sorted((r for r in detail if not r['premier_depart']),key=lambda r:(r['sla'],r['commande']))
    for name,rows in [('synthese',days),('commandes',detail),('actions',active),
                      ('anomalies',rejected),('controle',[status])]:
        save('exports/'+name+'.csv',rows)
    report(dict(days=days,actions=active,issues=rejected,control=status),
           'Point de quai de 8 h','Logistique  /  Lundi 21 décembre 2026',
           ('#172e4a','#215da4','#dfeefa'),
           ['Brief du matin','Commandes à traiter','Capacité et contrôles'])
    tests()


if __name__=='__main__':
    main()
