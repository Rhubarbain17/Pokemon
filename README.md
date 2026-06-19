# Pokémon Design Analysis
This project seeks to answer whether Gamefreak's design to each generation of Pokémon has been changed to the point of being unrecognisable to eariler generations. 

![Confusion Matrix for predicted vs actual stats for a random forest](./matrix.png)

*Note: This analysis only covers up to the current generation, which is 9*

This process is done by looking at several common attributes to each mon:
- Typing
- Stats
- Generation
- EvoStage
- Legendary/Mythical
- Regional

In the process of doing this, we will also be exploring different sub-inquiries as well. The process of the project is as followed:
1. How BST changes overtime
2.  Which types are more/less frequent
3. How type relates to stats
4. Generate a random forest to predict generation from other factors

## Key Findings
- Each generation, the average stat of pokémon have a BST increase of 5.47 points.
- Normal, Water, Poison, Ground, Flying, Psychic types typically have less pokémon introduced each new generation
- Grass, Ghost, Dragon, Dark, Steel types typically have more pokémon introduced each new generation
- Dual Dragon types are typically the strongest pokémon overall at 546.5
- Mono Bug types are typically the weakest pokémon overall at 285.2
- You can predict which generation each pokémon is from with a 28.7% accuracy

# Project Files
- api.py   — scrapes and cleans 1025 Pokémon from PokéAPI
- pokemon.ipynb     — full analysis, visualisations, and ML models
- pokemon.csv        — final dataset

## Methods
- Data collection: PokéAPI via requests
- EDA: pandas, matplotlib
- ML: linear regression (BST drivers), random forest classifier (gen prediction)

## How to Run
- python fetch_pokemon.py        *rebuilds pokemon.csv (~30 mins)*
- jupyter notebook analysis.ipynb

## Requirements
Python 3.10+, pandas, matplotlib, scikit-learn, requests