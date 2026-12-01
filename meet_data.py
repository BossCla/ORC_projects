"""Published benchmark data, separated from simulator assumptions."""
from math import log
CORDIS='https://cordis.europa.eu/project/id/792037/results'
D63='https://www.meet-h2020.com/wp-content/uploads/2021/12/MEET_Deliverable_D6.3_15102020_VF.pdf'
D65='https://www.meet-h2020.com/wp-content/uploads/2020/07/MEET_Deliverable_D6.5_30092019_VF.pdf'
D39='https://www.meet-h2020.com/wp-content/uploads/2021/12/MEET_WP3_D3.9_vf.pdf'
D76='https://www.meet-h2020.com/wp-content/uploads/2024/11/MEET_Deliverable_D7.6_VF-1.pdf'
EU='https://ec.europa.eu/research/participants/documents/downloadPublic?appId=PPGMS&documentIds='
DOCS=[
 ('D6.3','Adaptation et essais des trois ORC',D63+'#page=25','§2.3 et §2.4.5, tableaux 3–5','Comparer dimensionnement et essais usine.'),
 ('D6.4','Manuel et installation ORC',EU+'080166e5c38e1f08','CORDIS','Identifier les composants et conditions de fonctionnement.'),
 ('D6.5','Chaleur supplémentaire à Soultz',D65+'#page=6','pp. 5–6 et §2.2','Justifier les limites de réinjection.'),
 ('D6.9','Première série de démonstrations',EU+'080166e5e6f63277','CORDIS','Relever les conditions et performances en service.'),
 ('D6.13','Seconde série de démonstrations',EU+'080166e5f4390306','CORDIS','Discuter la transférabilité.'),
 ('D3.9','Modélisation hydrothermale et réinjection froide',D39+'#page=15','p. 15, fig. 5–7','Relier performance de surface et impact réservoir.'),
 ('D7.6','Projets EGS et stratégies européennes',D76+'#page=20','§2.2','Comparer les stratégies de valorisation.'),
 ('DST final','Outil de décision final',EU+'080166e5e4efc89e','CORDIS','Identifier les critères de choix technico-économiques.'),
 ('Autres','Caractérisation des dépôts, transport de saumure, essais de réinjection',CORDIS,'Catalogue CORDIS','Argumenter le choix des matériaux et les contraintes de chimie.')]
# Numbers from D6.3 tables 3–5: reported values, not recomputed.
# Reported turbine output / thermal power, not site net electricity.
FIELDS=['Site','Contexte','Statut','T entrée (°C)','T sortie (°C)','Débit (m³/h)','T entrée boucle froide (°C)','Q publié (kWth)','P turbine publiée (kW)','Source']
ROWS=[
 ('Chaunoy','Sédimentaire','Dimensionnement',90,76.4,20.16,21.3,319.51,16.98,'D6.3, tableau 3, p. 25'),
 ('Chaunoy','Sédimentaire','Essai usine',90.48,78.23,20,32.6,313.95,14.72,'D6.3, tableau 3, p. 25'),
 ('Grásteinn','Volcanique','Dimensionnement',115,93.3,25.2,10,640.52,40.23,'D6.3, tableau 4, p. 28'),
 ('Grásteinn','Volcanique','Essai usine',99,86.9,27,31.37,526.65,27.75,'D6.3, tableau 4, p. 28'),
 ('Soultz-sous-Forêts','Granite, chaleur résiduelle','Dimensionnement',65,61.5,108,25,439.56,15.92,'D6.3, tableau 5, p. 31'),
 ('Soultz-sous-Forêts','Granite, chaleur résiduelle','Essai usine',65.6,58.9,83,29.7,383.22,8.45,'D6.3, tableau 5, p. 31')]

def eta_pct(row): return 100*row[8]/row[7]

def reversible_fraction(row,approach):
    # Cold loop inlet is not the condensation temperature; approach is a student assumption.
    a,b=row[3]+273.15,row[4]+273.15
    c=row[6]+273.15+approach
    if not a>b>c: return None
    return ((a-b)-c*log(a/b))/(a-b)
