export default function BriefForm({ onSubmit, loading }) {
  const handleSubmit = (e) => {
    e.preventDefault()
    const form = e.target
    onSubmit({
      secteur: form.secteur.value,
      nom_business: form.nom_business.value,
      type_business: form.type_business.value,
      produits: form.produits.value,
      prix_moyen: form.prix_moyen.value,
      ville: form.ville.value,
      cible: form.cible.value,
      budget: parseInt(form.budget.value),
      objectif: form.objectif.value,
      situation: form.situation.value,
      reseaux_existants: form.reseaux_existants.value,
    })
  }

  return (
    <div className="min-h-screen bg-zinc-950 flex items-center justify-center px-4 py-12">
      <div className="w-full max-w-xl">

        {/* Header */}
        <div className="mb-10">
          <p className="text-emerald-400 text-sm font-mono tracking-widest uppercase mb-3">
            Marketing Engine DZ
          </p>
          <h1 className="text-white text-4xl font-bold leading-tight">
            Génère ta stratégie <br />
            <span className="text-emerald-400">en 30 secondes.</span>
          </h1>
          <p className="text-zinc-400 mt-3 text-sm">
            Plus tu nous donnes de détails, plus la stratégie sera précise.
          </p>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4">

          {/* Secteur + Nom */}
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="text-zinc-400 text-xs font-mono uppercase tracking-wider block mb-2">
                Secteur
              </label>
              <input
                name="secteur"
                placeholder="Restaurant, Vêtements..."
                required
                className="w-full bg-zinc-900 border border-zinc-800 text-white rounded-lg px-4 py-3 text-sm placeholder-zinc-600 focus:outline-none focus:border-emerald-500 transition-colors"
              />
            </div>
            <div>
              <label className="text-zinc-400 text-xs font-mono uppercase tracking-wider block mb-2">
                Nom du business
              </label>
              <input
                name="nom_business"
                placeholder="Chez Karim, Boutique Nour..."
                required
                className="w-full bg-zinc-900 border border-zinc-800 text-white rounded-lg px-4 py-3 text-sm placeholder-zinc-600 focus:outline-none focus:border-emerald-500 transition-colors"
              />
            </div>
          </div>

          {/* Type de business */}
          <div>
            <label className="text-zinc-400 text-xs font-mono uppercase tracking-wider block mb-2">
              Type de business
            </label>
            <select
              name="type_business"
              required
              className="w-full bg-zinc-900 border border-zinc-800 text-white rounded-lg px-4 py-3 text-sm focus:outline-none focus:border-emerald-500 transition-colors"
            >
              <option value="">Choisir...</option>
              <option value="boutique_physique">Boutique physique</option>
              <option value="vente_en_ligne">Vente en ligne</option>
              <option value="les_deux">Physique + En ligne</option>
              <option value="service">Prestation de service</option>
              <option value="restaurant">Restaurant / Café</option>
            </select>
          </div>

          {/* Produits */}
          <div>
            <label className="text-zinc-400 text-xs font-mono uppercase tracking-wider block mb-2">
              Produits / Services proposés
            </label>
            <textarea
              name="produits"
              placeholder="Ex: Burgers, pizzas, plats algériens... ou Robes, hijabs, accessoires..."
              required
              rows={2}
              className="w-full bg-zinc-900 border border-zinc-800 text-white rounded-lg px-4 py-3 text-sm placeholder-zinc-600 focus:outline-none focus:border-emerald-500 transition-colors resize-none"
            />
          </div>

          {/* Prix moyen + Ville */}
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="text-zinc-400 text-xs font-mono uppercase tracking-wider block mb-2">
                Prix moyen (DZD)
              </label>
              <input
                name="prix_moyen"
                placeholder="Ex: 800 DZD"
                required
                className="w-full bg-zinc-900 border border-zinc-800 text-white rounded-lg px-4 py-3 text-sm placeholder-zinc-600 focus:outline-none focus:border-emerald-500 transition-colors"
              />
            </div>
            <div>
              <label className="text-zinc-400 text-xs font-mono uppercase tracking-wider block mb-2">
                Ville
              </label>
              <input
                name="ville"
                placeholder="Alger, Oran, Béjaïa..."
                required
                className="w-full bg-zinc-900 border border-zinc-800 text-white rounded-lg px-4 py-3 text-sm placeholder-zinc-600 focus:outline-none focus:border-emerald-500 transition-colors"
              />
            </div>
          </div>

          {/* Cible */}
          <div>
            <label className="text-zinc-400 text-xs font-mono uppercase tracking-wider block mb-2">
              Cible
            </label>
            <input
              name="cible"
              placeholder="Femmes 25-40 ans, étudiants, familles..."
              required
              className="w-full bg-zinc-900 border border-zinc-800 text-white rounded-lg px-4 py-3 text-sm placeholder-zinc-600 focus:outline-none focus:border-emerald-500 transition-colors"
            />
          </div>

          {/* Situation */}
          <div>
            <label className="text-zinc-400 text-xs font-mono uppercase tracking-wider block mb-2">
              Situation actuelle
            </label>
            <select
              name="situation"
              required
              className="w-full bg-zinc-900 border border-zinc-800 text-white rounded-lg px-4 py-3 text-sm focus:outline-none focus:border-emerald-500 transition-colors"
            >
              <option value="">Choisir...</option>
              <option value="nouveau_lancement">Nouveau lancement</option>
              <option value="existant_pas_reseaux">Business existant sans réseaux sociaux</option>
              <option value="existant_avec_reseaux">Business existant avec réseaux sociaux</option>
              <option value="relancement">Relancement / Repositionnement</option>
            </select>
          </div>

          {/* Réseaux existants */}
          <div>
            <label className="text-zinc-400 text-xs font-mono uppercase tracking-wider block mb-2">
              Réseaux sociaux existants (optionnel)
            </label>
            <input
              name="reseaux_existants"
              placeholder="Ex: Instagram 2k abonnés, Facebook 500 likes..."
              className="w-full bg-zinc-900 border border-zinc-800 text-white rounded-lg px-4 py-3 text-sm placeholder-zinc-600 focus:outline-none focus:border-emerald-500 transition-colors"
            />
          </div>

          {/* Budget */}
          <div>
            <label className="text-zinc-400 text-xs font-mono uppercase tracking-wider block mb-2">
              Budget marketing (DZD)
            </label>
            <input
              name="budget"
              type="number"
              placeholder="50000"
              required
              className="w-full bg-zinc-900 border border-zinc-800 text-white rounded-lg px-4 py-3 text-sm placeholder-zinc-600 focus:outline-none focus:border-emerald-500 transition-colors"
            />
          </div>

          {/* Objectif */}
          <div>
            <label className="text-zinc-400 text-xs font-mono uppercase tracking-wider block mb-2">
              Objectif principal
            </label>
            <textarea
              name="objectif"
              placeholder="Ex: Attirer plus de clients le soir, lancer ma boutique en ligne, augmenter mes ventes pendant Ramadan..."
              required
              rows={3}
              className="w-full bg-zinc-900 border border-zinc-800 text-white rounded-lg px-4 py-3 text-sm placeholder-zinc-600 focus:outline-none focus:border-emerald-500 transition-colors resize-none"
            />
          </div>

          <button
            type="submit"
            disabled={loading}
            className="w-full bg-emerald-500 hover:bg-emerald-400 disabled:bg-zinc-700 disabled:text-zinc-500 text-black font-bold py-3 rounded-lg transition-colors text-sm tracking-wide"
          >
            {loading ? "Génération en cours..." : "Générer la stratégie →"}
          </button>

        </form>
      </div>
    </div>
  )
}