from agents.researcher import run_researcher
from agents.strategist import run_strategist

brief = {
    'secteur': 'restaurant',
    'nom_business': 'Test',
    'type_business': 'restaurant',
    'produits': 'couscous',
    'prix_moyen': '600',
    'ville': 'Oran',
    'cible': 'familles',
    'budget': 50000,
    'objectif': 'ventes',
    'situation': 'nouveau_lancement',
    'reseaux_existants': '',
    'description': ''
}

print("Test Researcher...")
r = run_researcher(brief)
print("Researcher OK" if 'erreur' not in r else f"Researcher ERREUR: {r}")

print("Test Strategist...")
s = run_strategist(brief, r)
print("Strategist OK" if 'erreur' not in s else f"Strategist ERREUR: {s}")