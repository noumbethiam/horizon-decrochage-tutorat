# Horizon : décrochage étudiant et tutorat

Analyse de survie du décrochage, effet du tutorat (IPTW, landmark semaine 8),
fiches d'alerte avec un LLM local, et tableau de bord Streamlit.

## Installation

```
pip install -r requirements.txt
```

Pour le résumé des messages par l'IA (facultatif) : installer [Ollama](https://ollama.com)
puis `ollama pull qwen2.5:3b`. Sans Ollama, l'application affiche « Résumé indisponible ».

## Lancer le tableau de bord (DB-01)

Depuis la racine du projet :

```
streamlit run app/app.py
```

- `src/horizon.py` : fonctions de calcul (données, modèle de Cox, fiches, résultats causaux)
- `app/app.py` : l'application (4 pages)
- `docs/explication_tableau_de_bord.md` : explication détaillée du code

Les données personnelles (`data/raw/`) ne sont pas utilisées par l'application :
elle lit uniquement `data/processed/` et `docs/figures/`.
