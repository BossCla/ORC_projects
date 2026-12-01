# MEET | Geothermal Surface Engineering Lab
TD M1 en français, non noté, avec rendu PDF. Application pédagogique indépendante inspirée des résultats publics du projet européen MEET (H2020, GA 792037). Ne constitue pas un outil officiel MEET ni un logiciel de dimensionnement industriel.

## Déploiement GitHub et Streamlit Community Cloud
1. Décompresser l'archive, créer un dépôt GitHub (par exemple `meet-surface-lab`) et y déposer **le contenu** du dossier, y compris `.streamlit` et `.github` si souhaité. `app.py` et `requirements.txt` doivent être à la racine du dépôt. Un dépôt public facilite l'accès.
2. Aller sur https://share.streamlit.io/ et se connecter avec GitHub. Créer une application, choisir le dépôt et la branche `main`, puis le fichier `app.py`. Choisir Python 3.12 dans les options avancées si disponible. Déployer.
3. Ouvrir l'URL de l'application et vérifier les onglets, les graphiques et l'export PDF avant de transmettre le lien Moodle. Aucun secret, compte étudiant ou clé API nécessaire.

### Local
```bash
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```
Tests : `pip install pytest && python -m pytest -q`.

## Déroulement pédagogique
Voir l'onglet Mission & sources : recherche guidée, bilan manuel, ORC, refroidissement, échangeurs, chaleur directe, PAC, cascades, analyses de sensibilité, recommandation par contexte. Trois contextes minimum. PDF obligatoire, sans note ni barème. Le PDF inclut les scénarios sauvegardés et les réponses ; joindre les graphiques exportés et schémas manuscrits au besoin. Les données de session peuvent disparaître après fermeture ou redémarrage ; exporter régulièrement le CSV et le PDF. L'onglet enseignant est public et ne contient pas de corrigé confidentiel.

## Limites scientifiques
- Tous les paramètres numériques des sept scénarios sont pédagogiques et modifiables. Les statuts et la nature des sites s'appuient sur les sources publiques listées dans l'app. Hesse hors MEET ; Göttingen prospectif.
- ORC par exergie de source finie avec rendement global et capacité maximale ; pas de fluide de travail, diagramme T-s, ni calcul des états par CoolProp. Modèle stationnaire d'eau liquide, cp et rho constants. Pas de dimensionnement constructeur ni de cycle flash calculé.
- Échangeur direct contre-courant à pincement terminal, UA calculé, PAC par COP de Carnot corrigé, rejet thermique du condenseur non valorisé ; énergie annuelle sur deux périodes (avec et sans demande de chaleur).
- Pression totale attribuée et débit imposés ; pas de simulation hydrodynamique, de dégradation temporelle ni de chimie. Pour les sites pétroliers, distinguer la consommation incrémentale de celle déjà attribuée à l'activité pétrolière.
- Le bilan thermique est vérifié indépendamment de la consommation de pompage et des auxiliaires électriques externes. L'export est local, sans collecte des données des étudiants par l'enseignant.

## Sources
- CORDIS : https://cordis.europa.eu/project/id/792037/reporting/fr
- Editorial du numéro spécial : https://doi.org/10.3390/geosciences12090341
- D6.3 ORC : https://www.meet-h2020.com/wp-content/uploads/2021/12/MEET_Deliverable_D6.3_15102020_VF.pdf
- D3.9 réinjection : https://www.meet-h2020.com/wp-content/uploads/2021/12/MEET_WP3_D3.9_vf.pdf

## Version 2 – Documents MEET
Onglet dédié aux livrables CORDIS, six points du D6.3 (dimensionnement / essais usine), export CSV Excel/Calc, validation formative des rendements et comparaison D6.5 / D3.9. Les données publiées restent séparées des scénarios de simulation. Les rapports D6.4, D6.9 et D6.13 sont référencés via CORDIS mais leur texte complet n’a pas été consulté. Aucune reproduction des rapports.
