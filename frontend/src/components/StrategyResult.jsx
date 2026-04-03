const Section = ({ label, children }) => (
    <div className="border border-zinc-800 rounded-xl p-5">
      <p className="text-emerald-400 text-xs font-mono uppercase tracking-widest mb-3">
        {label}
      </p>
      {children}
    </div>
  )
export default function StrategyResult({ strategy, onReset }) {
  const canaux = Array.isArray(strategy.canaux) ? strategy.canaux : []
  const idees = Array.isArray(strategy.idees_contenu) ? strategy.idees_contenu : []

  

  return (
    <div className="min-h-screen bg-zinc-950 px-4 py-12">
      <div className="max-w-2xl mx-auto">

        {/* Header */}
        <div className="mb-8 flex items-start justify-between">
          <div>
            <p className="text-emerald-400 text-xs font-mono uppercase tracking-widest mb-2">
              Stratégie générée
            </p>
            <h1 className="text-white text-3xl font-bold">
              Ton plan marketing
            </h1>
          </div>
          <button
            onClick={onReset}
            className="text-zinc-500 hover:text-white text-sm transition-colors mt-1"
          >
            ← Nouveau brief
          </button>
        </div>

        <div className="space-y-4">

          {/* Positionnement */}
          <Section label="Positionnement">
            <p className="text-zinc-300 text-sm leading-relaxed">
              {strategy.positionnement}
            </p>
          </Section>

          {/* Angle marketing */}
          <Section label="Angle marketing">
            <p className="text-zinc-300 text-sm leading-relaxed">
              {strategy.angle_marketing}
            </p>
          </Section>

          {/* Ton */}
          <Section label="Ton de communication">
            <p className="text-zinc-300 text-sm leading-relaxed">
              {typeof strategy.ton === "string"
                ? strategy.ton
                : JSON.stringify(strategy.ton)}
            </p>
          </Section>

          {/* Timing */}
          <Section label="Timing">
            <p className="text-zinc-300 text-sm leading-relaxed">
              {typeof strategy.timing === "string"
                ? strategy.timing
                : JSON.stringify(strategy.timing)}
            </p>
          </Section>

          {/* Canaux */}
          <Section label="Canaux recommandés">
            <div className="flex flex-wrap gap-2">
              {canaux.map((canal, i) => (
                <span
                  key={i}
                  className="bg-zinc-900 border border-zinc-700 text-zinc-300 text-xs px-3 py-1.5 rounded-full"
                >
                  {canal}
                </span>
              ))}
            </div>
          </Section>

          {/* Idées contenu */}
          <Section label="Idées de contenu">
            <div className="space-y-3">
              {idees.map((idee, i) => (
                <div key={i} className="flex gap-3">
                  <span className="text-emerald-400 font-mono text-xs mt-0.5">
                    {String(i + 1).padStart(2, "0")}
                  </span>
                  <p className="text-zinc-300 text-sm leading-relaxed">
                    {typeof idee === "string" ? idee : JSON.stringify(idee)}
                  </p>
                </div>
              ))}
            </div>
          </Section>

          {/* Budget */}
          <Section label="Répartition budget">
            <div className="grid grid-cols-3 gap-3">
              {Object.entries(strategy.budget_repartition || {}).map(([key, val]) => (
                <div key={key} className="bg-zinc-900 rounded-lg p-3">
                  <p className="text-zinc-500 text-xs capitalize mb-1">
                    {key.replace(/_/g, " ")}
                  </p>
                  <p className="text-white text-sm font-semibold">{val}</p>
                </div>
              ))}
            </div>
          </Section>

        </div>
      </div>
    </div>
  )
}