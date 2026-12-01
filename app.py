import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from dataclasses import replace,asdict
from model import Inputs,SITES,MODES,solve,validate
from report import pdf_report
import hmac

if not st.session_state.get("authenticated", False):

    st.title("🔒 Accès réservé – Module de Géothermie GEOLIN/PHYLTRE")
    st.info("Saisissez le mot de passe communiqué en cours.")

    with st.form("login"):
        password = st.text_input(
            "Mot de passe",
            type="password"
        )
        submitted = st.form_submit_button("Connexion")

    if submitted:
        if hmac.compare_digest(password, st.secrets["password"]):
            st.session_state["authenticated"] = True
            st.rerun()
        else:
            st.error("Mot de passe incorrect.")

    st.stop()

st.set_page_config(page_title='MEET | Surface Lab',page_icon='♨️',layout='wide')
st.title('MEET | Geothermal Surface Engineering Lab')
st.caption('M1 – Installations de surface · Version test 01.12.26')
refs={
 'CORDIS – bilan final MEET (2018–2022)':'https://cordis.europa.eu/project/id/792037/reporting/fr',
 'Éditorial du numéro spécial MEET (2022)':'https://doi.org/10.3390/geosciences12090341',
 'MEET D6.3 – adaptation des ORC':'https://www.meet-h2020.com/wp-content/uploads/2021/12/MEET_Deliverable_D6.3_15102020_VF.pdf',
 'MEET D3.10 – réinjection froide':'https://www.meet-h2020.com/wp-content/uploads/2021/12/MEET_WP3_D3.10_vf.pdf',
 'MEET – liste des résultats et publications':'https://cordis.europa.eu/project/id/792037/results',
 'Corrosion des échangeurs géothermiques (2021)':'https://doi.org/10.3390/geosciences11120498'}
with st.sidebar:
    st.header('1 · Ressource et contraintes')
    site=st.selectbox('Site / analogue',list(SITES))
    base,desc=SITES[site]
    st.caption(desc)
    def n(label,field,lo,hi,step=1.0):
        return st.number_input(label,min_value=float(lo),max_value=float(hi),value=float(getattr(base,field)),step=float(step),key=site+field)
    hot=n('Température en tête de puits (°C)','hot',30,250)
    flow=n('Débit massique d’eau (kg/s)','flow',.1,150,.5)
    reinj=n('Réinjection minimale (°C)','reinj',5,180)
    cp=n('Capacité thermique (kJ/kg/K)','cp',2.5,4.5,.1)
    rho=n('Masse volumique (kg/m³)','rho',800,1300,10)
    dp=n('Pression différentielle totale attribuée (bar)','dp',0,100,.5)
    pump_eff=n('Rendement pompage','pump_eff',.1,1,.05)
    hours=n('Fonctionnement annuel (h)','hours',0,8760,100)
    heat_hours=n('Heures de demande de chaleur (h)','heat_hours',0,8760,100)
    st.header('2 · Installation de surface')
    mode=st.selectbox('Architecture',MODES,index=2)
    ambient=n('Température source froide (°C)','ambient',-10,40)
    cond_approach=n('Approche condenseur (K)','cond_approach',3,35)
    pinch=n('Écart minimal échangeurs (K)','pinch',1,20)
    orc_out=n('Sortie ORC cible (°C)','orc_out',15,200)
    ex_eff=n('Rendement exergétique ORC','ex_eff',.05,.8,.05)
    orc_cap=n('Puissance électrique ORC maximale (kW)','orc_cap',0,20000,20)
    aux_frac=n('Auxiliaires ORC / production brute','aux_frac',0,.5,.01)
    supply=n('Départ réseau (°C)','supply',25,150)
    ret=n('Retour réseau (°C)','ret',10,130)
    heat_cap=n('Demande maximale livrée (kW)','heat_cap',0,30000,100)
    heat_loss=n('Pertes réseau (fraction)','heat_loss',0,.3,.01)
    hp_eff=n('Fraction du COP de Carnot','hp_eff',.2,.7,.05)
    hp_cap=n('Capacité thermique PAC (kW)','hp_cap',0,30000,100)
    cooling_rise=n('Échauffement eau de refroidissement (K)','cooling_rise',2,20)
i=Inputs(hot,flow,cp,rho,reinj,dp,pump_eff,ambient,cond_approach,pinch,orc_out,ex_eff,orc_cap,aux_frac,supply,ret,heat_cap,heat_loss,hours,heat_hours,hp_eff,hp_cap,cooling_rise)
try: r=solve(i,mode)
except ValueError as e: st.error(str(e)); st.stop()
st.info('Les données numériques sont des scénarios pédagogiques inspirés de MEET, et non des données d’exploitation certifiées. Modèle monophasique à propriétés constantes.')
tabs=st.tabs(['Mission & sources','Simulateur','Comparer les architectures','Sensibilité','Technologies & équations','Rendu PDF','Enseignant'])
with tabs[0]:
    st.subheader('Mission : choisir une architecture de surface adaptée à la ressource')
    st.write('En groupes de 2 à 4 ou individuellement, comparez au minimum trois contextes géologiques. Argumentez le compromis chaleur / électricité / consommation des auxiliaires. Durée indicative : 5 à 6 h.')
    st.markdown('''**A – Recherche guidée (45 min).** Documenter trois sites, dont un volcanique et un granitique : géologie, température, débit si publié, technologie et statut (pilote / exploitation / prospect). Distinguer données mesurées et hypothèses.

**B – Bilan énergétique (45 min).** Calculer à la main la puissance disponible puis comparer au simulateur. Expliquer pourquoi le potentiel électrique est inférieur à la puissance thermique.

**C – ORC et refroidissement (60 min).** Comparer 5, 15 et 30 °C à la source froide, deux températures de sortie ORC et trois débits. Identifier une configuration où la puissance nette devient négative.

**D – Chaleur et cascades (60 min).** Comparer chaleur seule, ORC seul et les deux ordres de cascade sur les trois sites. Tester un réseau 70/40 °C puis 50/30 °C. Discuter le pincement, la PAC et la réinjection.

**E – Décision d’ingénierie (60 min).** Proposer une chaîne de surface par site et un schéma légendé. Quantifier les bilans annuels, le compromis saisonnier, les risques de dépôts, corrosion et refroidissement. Discuter un système vapeur/flash pour une ressource volcanique haute température.

**F – Synthèse (45 min).** Comparer vos résultats à la littérature ; enregistrer au moins trois scénarios et télécharger le PDF. Ajouter au besoin vos figures et calculs manuscrits au PDF final. Aucun barème.''')
    for label,url in refs.items(): st.markdown(f'- [{label}]({url})')
    st.caption('MEET a testé des unités de 20 kW électriques à Chaunoy et Cazaux, et de 40 kW en Islande (bilan CORDIS). À Soultz, le projet a étudié la réinjection jusqu’à 40 °C ; ce n’est pas une température universellement admissible.')
with tabs[1]:
    st.subheader(mode)
    c=st.columns(4)
    for col,(label,val) in zip(c,[('Chaleur prélevée',r['extracted_kw']),('Électricité brute ORC',r['gross_kw']),('Électricité nette signée',r['net_kw']),('Chaleur livrée',r['useful_kw'])]): col.metric(label,f'{val:,.1f} kW')
    if r['net_kw']<0: st.warning('Bilan électrique négatif : import d’électricité nécessaire. Pour la chaleur directe et la PAC, ce n’est pas en soi un échec.')
    if r['extracted_kw']<=1e-8: st.warning('Aucune valorisation dans cette configuration : vérifier températures, pincement et capacités.')
    a,b,c=st.columns(3); a.metric('Réinjection calculée',f"{r['out_c']:.1f} °C"); b.metric('Électricité annuelle nette',f"{r['net_mwh']:.1f} MWh"); c.metric('Chaleur annuelle livrée',f"{r['heat_mwh']:.1f} MWh")
    stage=pd.DataFrame(r['stages'],columns=['Étape','Température (°C)']); fig=px.line(stage,x='Étape',y='Température (°C)',markers=True); fig.add_hline(y=i.reinj,line_dash='dash',annotation_text='Réinjection minimale'); st.plotly_chart(fig,use_container_width=True)
    balances=pd.DataFrame({'Flux':['Chaleur livrée','Pertes réseau','Électricité brute ORC','Rejet condenseur','Chaleur non prélevée','Pompage','Auxiliaires ORC','Compresseur PAC'],'kW':[r['useful_kw'],r['network_loss_kw'],r['gross_kw'],r['rejected_kw'],r['unused_kw'],-r['pump_kw'],-r['aux_kw'],-r['hp_kw']]}); st.plotly_chart(px.bar(balances,x='Flux',y='kW',color='Flux'),use_container_width=True)
    c=st.columns(4); c[0].metric('Rendement ORC brut',f"{r['orc_eff_pct']:.2f} %"); c[1].metric('UA échangeur direct',f"{r['ua_kw_k']:.1f} kW/K"); c[2].metric('Eau de refroidissement',f"{r['cooling_kg_s']:.2f} kg/s"); c[3].metric('COP PAC',f"{r['cop']:.2f}")
    st.caption('Flux en régime stationnaire pendant la demande de chaleur. La chaleur non prélevée est évaluée par rapport à la limite de réinjection. Le rejet du condenseur n’est pas récupéré dans cette configuration. Le bilan annuel tient compte des heures de demande.')
with tabs[2]:
    st.subheader('Même ressource, cinq configurations')
    results=[solve(i,m) for m in MODES]
    df=pd.DataFrame([{'Architecture':x['mode'],'Chaleur (MWh/an)':x['heat_mwh'],'Électricité nette (MWh/an)':x['net_mwh'],'Réinjection (°C)':x['out_c']} for x in results]); st.dataframe(df.round(2),hide_index=True)
    st.plotly_chart(px.bar(df,x='Architecture',y=['Chaleur (MWh/an)','Électricité nette (MWh/an)'],barmode='group'),use_container_width=True)
    st.caption('Les MWh thermiques et électriques ne sont pas équivalents en qualité ni en valeur. Un bilan électrique négatif est une consommation.')
    st.subheader('Comparaison des sites – scénarios de référence')
    allrows=[]
    for s,(p,_) in SITES.items():
        for m in MODES:
            z=solve(p,m); allrows.append({'Site':s,'Architecture':m,'Chaleur MWh/an':z['heat_mwh'],'Électricité nette MWh/an':z['net_mwh']})
    allsites=pd.DataFrame(allrows); st.dataframe(allsites.round(2),hide_index=True); st.download_button('Exporter la comparaison CSV',allsites.to_csv(index=False).encode('utf-8-sig'),'comparaison_meet.csv','text/csv')
with tabs[3]:
    st.subheader('Explorer la réponse du système')
    fields={'Température de production (°C)':('hot',max(i.reinj+1,30),250),'Débit (kg/s)':('flow',.1,150),'Source froide (°C)':('ambient',-10,40),'Sortie ORC (°C)':('orc_out',15,200),'Réinjection minimale (°C)':('reinj',5,min(180,i.hot-1)),'Pression différentielle (bar)':('dp',0,100),'Départ réseau (°C)':('supply',i.ret+1, max(i.ret+2,150))}
    selection=st.selectbox('Paramètre balayé',list(fields)); f,lo,hi=fields[selection]
    if lo<hi:
        xs=np.linspace(lo,hi,61); data=[]
        for x in xs:
            rr=solve(replace(i,**{f:float(x)}),mode); data.append({selection:x,'Électricité nette (kW)':rr['net_kw'],'Chaleur livrée (kW)':rr['useful_kw']})
        sweep=pd.DataFrame(data); st.plotly_chart(px.line(sweep,x=selection,y=['Électricité nette (kW)','Chaleur livrée (kW)']),use_container_width=True); st.download_button('Exporter le balayage CSV',sweep.to_csv(index=False).encode('utf-8-sig'),'sensibilite.csv','text/csv')
    st.subheader('Tornado : effet d’une variation de ±20 %')
    tornado=[]
    for label,(f,lo,hi) in fields.items():
        value=getattr(i,f); low=max(lo,min(hi,value*.8)); high=max(lo,min(hi,value*1.2))
        l=solve(replace(i,**{f:low}),mode)['net_kw']; h=solve(replace(i,**{f:high}),mode)['net_kw']; tornado.append({'Paramètre':label,'−20 % (borné)':l-r['net_kw'],'+20 % (borné)':h-r['net_kw']})
    st.plotly_chart(px.bar(pd.DataFrame(tornado),y='Paramètre',x=['−20 % (borné)','+20 % (borné)'],barmode='group',orientation='h'),use_container_width=True)
    st.caption('Variations isolées autour du scénario, bornées à des valeurs admissibles. Ce ne sont pas des distributions probabilistes.')
with tabs[4]:
    st.subheader('Chaînes de conversion et hypothèses')
    st.graphviz_chart('digraph { rankdir=LR; node [shape=box]; "Production" -> "Échangeur ORC" -> "Échangeur réseau" -> "Réinjection"; "Échangeur ORC" -> "Turbine" -> "Alternateur"; "Turbine" -> "Condenseur" -> "Pompe ORC" -> "Échangeur ORC"; "Échangeur réseau" -> "Réseau de chaleur"; }')
    st.markdown('**ORC :** boucle fermée de fluide organique ; évaporateur, turbine, génératrice, condenseur et pompe. La saumure ne traverse pas la turbine. Le cycle est ici approché par le travail réversible d’une source finie, corrigé par un rendement exergétique global.')
    st.latex(r'Q=\dot m c_p(T_{in}-T_{out})')
    st.latex(r'W_{rev}=\dot m c_p[(T_{in}-T_{out})-T_c\ln(T_{in}/T_{out})]')
    st.latex(r'W_{ORC}=\eta_{ex}W_{rev},\qquad W_{pompe}=\frac{\dot m\Delta p}{\rho\eta_p}')
    st.write('Températures absolues en kelvins dans le logarithme. Le condenseur est représenté par une température effective égale à la source froide + approche. Le rendement exergétique inclut les pertes internes du cycle et n’est pas un rendement thermique. La capacité ORC limite le prélèvement thermique par inversion numérique.')
    st.latex(r'UA=Q/\Delta T_{lm},\quad \Delta T_{lm}=\frac{\Delta T_1-\Delta T_2}{\ln(\Delta T_1/\Delta T_2)}')
    st.write('Échangeur à contre-courant, écarts terminaux suffisants, aucune modélisation détaillée de l’encrassement. UA est une conductance, pas une surface : A = UA/U si U est connu.')
    st.latex(r'COP=\eta_{PAC}\frac{T_{cond}}{T_{cond}-T_{evap}},\quad Q_{chaud}=Q_{source}+W_{comp}')
    st.write('PAC : températures effectives approchées par le départ réseau + pincement et la réinjection minimale − pincement. Modèle conservateur, pas de courbe constructeur. Aucune PAC calculée si la température de source effective dépasse celle du condenseur : préférer l’échange direct.')
    st.markdown('**Vapeur sèche / flash :** pour les fluides à haute enthalpie, une séparation vapeur-liquide puis détente de la vapeur peut être adaptée. Le modèle présent suppose de l’eau liquide monophasique et ne calcule pas le titre vapeur, la séparation ni la turbine vapeur. Comparer les architectures à partir de la littérature, sans extrapoler le modèle ORC à un réservoir diphasique.')
    st.markdown('**Contraintes réelles :** analyse des gaz dissous, pression de maintien en phase liquide, précipitation de silice/carbonates, corrosion, refroidissement, limites d’injection et disponibilité du réseau. Les valeurs de pression et de débit sont imposées ; pas de couplage réservoir dynamique.')
with tabs[5]:
    st.subheader('Rendu PDF obligatoire – non noté')
    if 'saved' not in st.session_state: st.session_state.saved=[]
    label=st.text_input('Nom du scénario',value=f'{site.split("|")[0].strip()} – {mode}',key=site+mode+'label')
    if st.button('Enregistrer le scénario courant'):
        st.session_state.saved.append({'label':label,'Site':site,'Architecture':mode,**asdict(i),**{k:v for k,v in r.items() if k not in ('stages','mode')}})
    if st.session_state.saved:
        st.dataframe(pd.DataFrame(st.session_state.saved)[['label','Site','Architecture','net_mwh','heat_mwh','out_c']],hide_index=True)
        if st.button('Supprimer le dernier scénario'): st.session_state.saved.pop(); st.rerun()
        st.download_button('Sauvegarder les scénarios (CSV)',pd.DataFrame(st.session_state.saved).to_csv(index=False).encode('utf-8-sig'),'scenarios_meet.csv','text/csv')
    names=st.text_input('Noms des participants')
    notes={k:st.text_area(k,height=120) for k in ['Calculs et vérification manuelle','Comparaison des technologies et schémas (à joindre si nécessaire)','Analyse de sensibilité et contraintes','Recommandations par site et conclusion','Références bibliographiques complètes']}
    st.caption('Les scénarios et réponses ne sont pas stockés sur un serveur de cours. Téléchargez régulièrement ; le PDF final est à déposer sur Moodle. Les graphiques peuvent être exportés via leur barre d’outils et joints au PDF.')
    st.download_button('Télécharger le rapport PDF',pdf_report(site,names,st.session_state.saved,notes),'TD_MEET_surface.pdf','application/pdf',disabled=not(names.strip() and len(st.session_state.saved)>=3 and all(v.strip() for v in notes.values())))
    if len(st.session_state.saved)<3: st.info('Enregistrer au moins trois scénarios, sur trois contextes différents de préférence, et renseigner les champs pour activer le PDF.')
with tabs[6]:
    st.subheader('Mode enseignant – pistes de discussion')
    st.caption('Onglet ouvert : ne contient pas de corrigé secret ni de dispositif d’évaluation.')
    st.markdown('''- Comparer les configurations à demande égale et avec la même frontière de pompage : un puits pétrolier peut avoir des consommations déjà attribuées à la production d’huile.
- Un ORC est pénalisé par une faible température de production, un condenseur chaud et les auxiliaires. Réduire la sortie ORC accroît le prélèvement mais peut supprimer la chaleur valorisable en aval.
- Un réseau basse température peut être plus compatible avec une ressource modeste. Une PAC consomme de l’électricité mais permet de relever le niveau thermique.
- Une puissance thermique élevée n’est pas synonyme de forte puissance électrique : raisonner en exergie et en adéquation au besoin.
- La réinjection minimale est une contrainte à justifier par la géochimie et la durabilité du réservoir ; elle n’est pas seulement une variable économique.
- Les scénarios ne représentent pas les performances mesurées de MEET. Demander aux étudiants de vérifier les hypothèses par les livrables et les articles.''')
    st.write('Résidu du bilan thermique (kW) :',round(r['balance_kw'],9)); st.write('Entrées du scénario :',asdict(i))
