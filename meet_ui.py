import streamlit as st
import pandas as pd
from meet_data import DOCS,FIELDS,ROWS,eta_pct,CORDIS

def show_meet():
    st.header('Des livrables scientifiques au choix technologique')
    st.caption('MEET · Horizon 2020 · Grant Agreement 792037 · 2018–2022')
    st.markdown(f'[Catalogue officiel CORDIS]({CORDIS})')
    for code,title,url,location,task in DOCS:
        with st.expander(f'{code} — {title}'):
            st.markdown(f'[Consulter le document]({url}) · {location}')
            st.write(task)
    st.warning('Les liens CORDIS peuvent ouvrir un module de téléchargement. Les rapports D6.4, D6.9 et D6.13 sont référencés mais leur contenu intégral n’a pas été vérifié ici.')
    st.subheader('Étude expérimentale : trois ORC, deux conditions')
    st.markdown('**D6.3 — tableaux 3, 4 et 5 (pp. 25, 28, 31).** Les points de dimensionnement sont des prévisions ; les essais sont des mesures sur banc constructeur, pas des résultats annuels en service. Les puissances sont celles publiées pour la turbine, pas le bilan net du site.')
    df=pd.DataFrame(ROWS,columns=FIELDS)
    st.dataframe(df,hide_index=True,use_container_width=True)
    st.download_button('Télécharger les données publiées (CSV pour Excel/Calc)',df.to_csv(index=False,sep=';',decimal=',').encode('utf-8-sig'),'MEET_D63_points.csv','text/csv')
    st.markdown('''**Travail à réaliser en autonomie :**

1. Dans Excel ou Calc, calculer le rendement brut à partir des puissances publiées, puis tracer un diagramme comparant dimensionnement et essai pour les trois sites.
2. Calculer les variations relatives de puissance thermique et électrique. Comparer les températures des boucles chaude et froide et proposer une explication physique. Identifier les autres facteurs qui varient simultanément.
3. Estimer la puissance thermique à partir du débit volumique et du refroidissement de la saumure avec des propriétés de fluide justifiées. Comparer à la puissance publiée sans supposer que les données doivent parfaitement coïncider.
4. À partir du §2.3 et des annexes du D6.3, comparer les échangeurs et les matériaux selon la chimie du fluide et les conditions du site.
5. Dans le simulateur, construire des scénarios proches de ces points. Distinguer température de source froide, température de condensation et approche thermique. Ne pas traiter les écarts modèle–mesure comme une erreur de calcul systématique.
6. Expliquer pourquoi l’ORC additionnel de Soultz valorise une chaleur résiduelle, alors que celui de Grásteinn est alimenté par une ressource volcanique. Discuter l’intérêt d’une chaleur directe et des cascades.''')
    st.subheader('Contrôle de vos rendements — sans afficher la réponse')
    case=st.selectbox('Point à vérifier',range(len(ROWS)),format_func=lambda j:f'{ROWS[j][0]} — {ROWS[j][2]}')
    with st.form('meet_check'):
        answer=st.number_input('Votre rendement brut (%)',min_value=0.,max_value=100.,step=.1,value=None)
        checked=st.form_submit_button('Vérifier')
    if checked:
        if answer is None: st.info('Saisir votre résultat.')
        else:
            err=abs(answer-eta_pct(ROWS[case]))/eta_pct(ROWS[case])
            if err<=.03: st.success('Cohérent à 3 % près.')
            elif err<=.15: st.warning('Proche : vérifier arrondis et conversions.')
            else: st.error('À revoir : vérifier le rapport des puissances et les unités.')
    st.subheader('Soultz : du puits à la chaleur résiduelle')
    st.graphviz_chart('digraph { rankdir=LR; node [shape=box]; "Saumure produite" -> "ORC principal" -> "ORC additionnel / échangeur" -> "Réinjection"; "ORC principal" -> "Électricité"; "ORC additionnel / échangeur" -> "Valorisation additionnelle"; }')
    st.write('D6.5 (2019), p. 6 : environ 150 °C en production, 30 L/s, ORC principal de 1,7 MW électrique. La saumure résiduelle se situe entre 60 et 80 °C selon les conditions de fonctionnement. Ne pas confondre ces températures avec celles de l’entrée de l’ORC additionnel (D6.3).')
    st.write('D3.9 (2021), p. 15 : la puissance moyenne préliminaire de l’ORC additionnel est d’environ 16 kW. L’effet sur la température de réinjection n’était pas détectable dans ces conditions. Discuter le rapport d’échelle avec l’ORC principal.')
    st.markdown('**Rendu :** intégrer vos calculs, graphiques Excel/Calc et références (livrable, page, tableau/figure) dans le rapport PDF. Aucun barème.')
