"""Screening models; power kW, temperature °C, mass flow kg/s, pressure bar."""
from dataclasses import dataclass, replace, asdict
from math import log

@dataclass(frozen=True)
class Inputs:
    hot: float=160; flow: float=30; cp: float=4.0; rho: float=1050
    reinj: float=65; dp: float=15; pump_eff: float=.75
    ambient: float=15; cond_approach: float=12; pinch: float=5
    orc_out: float=85; ex_eff: float=.45; orc_cap: float=3000
    aux_frac: float=.07; supply: float=70; ret: float=40
    heat_cap: float=3000; heat_loss: float=.05; hours: float=7500
    heat_hours: float=4500; hp_eff: float=.45; hp_cap: float=3000
    cooling_rise: float=8

# All numerical presets are illustrative, not site measurements.
SITES = {
 'Soultz-sous-Forêts | granite fracturé': (Inputs(hot=160,flow=30,reinj=65,dp=18,orc_out=85), 'EGS : refroidissement supplémentaire et dépôts; fonctionnement à faible température de réinjection étudié par MEET.'),
 'Soultz-sous-Forêts | ORC additionnel, chaleur résiduelle': (Inputs(hot=65,flow=30,cp=3.9,rho=1050,reinj=50,dp=.5,orc_out=61.5,orc_cap=40,heat_cap=500,supply=45,ret=30,ambient=25,cond_approach=5), 'Scénario pédagogique proche du point nominal D6.3, tableau 5. Frontière de calcul : aval de l’ORC principal ; le pompage attribué est incrémental et hypothétique.'),
 'Grásteinn | volcanique': (Inputs(hot=115,flow=5,cp=4.18,rho=990,reinj=55,dp=3,orc_out=75,orc_cap=40,heat_cap=500,supply=60,ret=35), 'Mini-ORC sur eau chaude; arbitrage entre électricité et chaleur agricole.'),
 'Krauma | volcanique': (Inputs(hot=90,flow=7,cp=4.18,rho=990,reinj=35,dp=2,orc_out=55,orc_cap=40,heat_cap=700,supply=50,ret=30), 'Chaleur résiduelle et usage thermal; modèle monophasique, non pas centrale vapeur.'),
 'Chaunoy | sédimentaire, puits pétrolier': (Inputs(hot=92,flow=6,reinj=50,dp=3,orc_out=65,orc_cap=20,heat_cap=400,supply=55,ret=35), 'Coproduction eau-huile; débit d’eau uniquement, pompage incrémental à discuter.'),
 'Cazaux | sédimentaire, puits pétrolier': (Inputs(hot=75,flow=8,reinj=40,dp=3,orc_out=55,orc_cap=20,heat_cap=450,supply=50,ret=30), 'Mini-ORC et alternative chaleur directe; débit d’eau uniquement.'),
 'Göttingen | socle métasédimentaire, prospect': (Inputs(hot=95,flow=18,reinj=45,dp=20,orc_out=65,orc_cap=500,heat_cap=2200,supply=75,ret=45), 'Scénario prospectif de réseau de chaleur, non installation MEET réalisée.'),
 'Hesse | Rotliegend, prospect hors MEET': (Inputs(hot=162,flow=84,cp=3.9,rho=1050,reinj=70,dp=25,orc_out=95,orc_cap=5000,heat_cap=10000), 'Continuité avec le TD papier : 80 L/s × 1,05 kg/L = 84 kg/s.')
}
MODES=['Chaleur directe','ORC seul','Cascade ORC → chaleur','Cascade chaleur → ORC','Pompe à chaleur']

def validate(i):
    if i.hot <= i.reinj: raise ValueError('La température de production doit dépasser la réinjection minimale.')
    if i.supply <= i.ret: raise ValueError('Le départ réseau doit être plus chaud que le retour.')
    if not 0 <= i.heat_hours <= i.hours <= 8760: raise ValueError('Heures de chaleur ≤ heures de fonctionnement ≤ 8760.')
    if min(i.flow,i.cp,i.rho,i.pump_eff,i.cooling_rise,i.pinch) <= 0: raise ValueError('Paramètres physiques strictement positifs requis.')

def orc(i, t):
    # Finite-source reversible work, with effective sink temperature. No working-fluid simulation.
    sink=i.ambient+i.cond_approach+273.15
    out=max(i.reinj,i.orc_out,sink-273.15+i.pinch)
    if t<=out: return 0.,0.,t
    C=i.flow*i.cp; hi=t+273.15; lo=out+273.15
    def work(l): return i.ex_eff*C*((hi-l)-sink*log(hi/l))
    # Capacity clips thermal extraction, not just electrical output.
    if work(lo)>i.orc_cap:
        a,b=lo,hi
        for _ in range(60):
            m=(a+b)/2
            if work(m)>i.orc_cap: a=m
            else: b=m
        lo=b
    return C*(hi-lo),max(0.,work(lo)),lo-273.15

def heat(i,t):
    if t < i.supply+i.pinch: return 0.,t,0.
    low=max(i.reinj,i.ret+i.pinch)
    q=max(0.,min(i.flow*i.cp*(t-low),i.heat_cap/(1-i.heat_loss)))
    out=t-q/(i.flow*i.cp)
    if q<=0: return 0.,t,0.
    d1=t-i.supply; d2=out-i.ret
    lm=d1 if abs(d1-d2)<1e-8 else (d1-d2)/log(d1/d2)
    return q,out,q/lm

def hp(i,t):
    # Simplified heat pump using a conservative source temperature at evaporator outlet.
    low=max(i.reinj, i.pinch+1)
    if t<=low: return 0.,0.,0.,t,0.
    source=low-i.pinch+273.15; sink=i.supply+i.pinch+273.15
    if source>=sink: return 0.,0.,0.,t,0. # direct exchanger is preferable
    cop=i.hp_eff*sink/(sink-source)
    if cop<=1: return 0.,0.,0.,t,0.
    qsrc=min(i.flow*i.cp*(t-low),i.hp_cap*(1-1/cop),i.heat_cap/(1-i.heat_loss)*(1-1/cop))
    p=qsrc/(cop-1); q=qsrc+p
    return qsrc,p,q,t-qsrc/(i.flow*i.cp),cop

def solve(i, mode):
    validate(i)
    t=i.hot; qorc=e=qheat=ua=qsrc=php=qhp=cop=0.; stages=[('Production',t)]
    if mode=='Pompe à chaleur':
        qsrc,php,qhp,t,cop=hp(i,t); stages.append(('Après PAC',t))
    else:
        sequence={'Chaleur directe':['heat'],'ORC seul':['orc'],'Cascade ORC → chaleur':['orc','heat'],'Cascade chaleur → ORC':['heat','orc']}[mode]
        for step in sequence:
            if step=='orc': qorc,e,t=orc(i,t); stages.append(('Après ORC',t))
            else: qheat,t,ua=heat(i,t); stages.append(('Après échangeur',t))
    qextract=qorc+qheat+qsrc
    active=qextract>1e-8
    pump=i.flow/i.rho*i.dp*1e5/i.pump_eff/1000 if active else 0.
    aux=e*i.aux_frac; net=e-pump-aux-php
    delivered=(qheat+qhp)*(1-i.heat_loss); loss=(qheat+qhp)*i.heat_loss
    reject=qorc-e
    # Seasonal accounting: heat-led equipment only during heat hours, ORC alone otherwise.
    heat_period=i.heat_hours if mode!='ORC seul' else i.hours
    if mode.startswith('Cascade'):
        other=solve(replace(i,heat_hours=i.hours),'ORC seul')['net_kw']
        annual_net=(net*heat_period+other*(i.hours-heat_period))/1000
    else: annual_net=net*heat_period/1000
    return dict(mode=mode,extracted_kw=qextract,orc_heat_kw=qorc,gross_kw=e,net_kw=net,pump_kw=pump,aux_kw=aux,hp_kw=php,
        useful_kw=delivered,network_loss_kw=loss,rejected_kw=reject,unused_kw=max(0.,i.flow*i.cp*(t-i.reinj)),out_c=t,
        orc_eff_pct=100*e/qorc if qorc else 0.,ua_kw_k=ua,cop=cop,cooling_kg_s=reject/(4.18*i.cooling_rise),
        net_mwh=annual_net,heat_mwh=delivered*heat_period/1000,stages=stages,
        balance_kw=qextract+php-e-reject-delivered-loss)
