export default function BriefForm({ onSubmit, loading }) {
  const handleSubmit = (e) => {
    e.preventDefault()
    const form = e.target
    onSubmit({
      secteur: form.secteur.value,
      ville: form.ville.value,
      cible: form.cible.value,
      budget: parseInt(form.budget.value),
      objectif: form.objectif.value,
    })
  }

  return (
    <div className="min-h-screen bg-zinc-950 flex items-center justify-center px-4">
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
            Décris ton business, on s'occupe du reste.
          </p>
        </div>

        {/* Form */}
        <form onSubmit={handleSubmit} className="space-y-4">

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="text-zinc-400 text-xs font-mono uppercase tracking-wider block mb-2">
                Secteur
              </label>
              <input
                name="secteur"
                placeholder="Fast-food, Vêtements..."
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

          <div>
            <label className="text-zinc-400 text-xs font-mono uppercase tracking-wider block mb-2">
              Cible
            </label>
            <input
              name="cible"
              placeholder="Étudiants 18-24 ans, Femmes actives..."
              required
              className="w-full bg-zinc-900 border border-zinc-800 text-white rounded-lg px-4 py-3 text-sm placeholder-zinc-600 focus:outline-none focus:border-emerald-500 transition-colors"
            />
          </div>

          <div>
            <label className="text-zinc-400 text-xs font-mono uppercase tracking-wider block mb-2">
              Budget (DZD)
            </label>
            <input
              name="budget"
              type="number"
              placeholder="5000"
              required
              className="w-full bg-zinc-900 border border-zinc-800 text-white rounded-lg px-4 py-3 text-sm placeholder-zinc-600 focus:outline-none focus:border-emerald-500 transition-colors"
            />
          </div>

          <div>
            <label className="text-zinc-400 text-xs font-mono uppercase tracking-wider block mb-2">
              Objectif
            </label>
            <textarea
              name="objectif"
              placeholder="Augmenter les ventes le soir, attirer plus de clients..."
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