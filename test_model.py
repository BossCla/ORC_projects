from dataclasses import replace
from model import *
from report import pdf_report
import math

def test_balance():
    for i,_ in SITES.values():
        for m in MODES:
            r=solve(i,m)
            assert abs(r['balance_kw']) < 1e-7
            assert r['out_c'] >= i.reinj-1e-7
            assert r['gross_kw'] <= i.orc_cap+1e-7
            assert r['useful_kw'] <= i.heat_cap+1e-7
            assert r['rejected_kw'] >= -1e-7
            assert r['extracted_kw'] <= i.flow*i.cp*(i.hot-i.reinj)+1e-7

def test_orc():
    i=Inputs(orc_cap=10000)
    assert solve(replace(i,ambient=30),'ORC seul')['gross_kw'] < solve(i,'ORC seul')['gross_kw']
    assert solve(replace(i,orc_cap=20),'ORC seul')['gross_kw']<=20+1e-8
    assert solve(replace(i,orc_cap=0),'ORC seul')['extracted_kw']<1e-8

def test_heat():
    i=Inputs(hot=90,reinj=35,supply=70,ret=40,heat_cap=1e6)
    assert math.isclose(solve(i,'Chaleur directe')['out_c'],45)
    assert solve(replace(i,supply=90),'Chaleur directe')['useful_kw']==0
    assert solve(replace(i,heat_cap=0),'Chaleur directe')['pump_kw']==0

def test_season():
    i=Inputs(heat_hours=0)
    assert math.isclose(solve(i,'Cascade ORC → chaleur')['net_mwh'],solve(i,'ORC seul')['net_mwh'])
    assert solve(i,'Chaleur directe')['heat_mwh']==0

def test_pdf():
    assert pdf_report('Hesse','Test',[{'label':'Test','flow':1.2}],{'Conclusion':'Énergie & chaleur'})[:4]==b'%PDF'

def test_meet_benchmarks():
    from meet_data import ROWS, eta_pct, reversible_fraction
    assert len(ROWS)==6
    assert round(eta_pct(ROWS[1]),1)==4.7
    assert round(eta_pct(ROWS[3]),1)==5.3
    assert round(eta_pct(ROWS[5]),1)==2.2
    assert all(0<eta_pct(r)<100 for r in ROWS)
    assert all(reversible_fraction(r,5)>0 for r in ROWS)
