const toString = (val) => {
  if (!val) return ""
  if (typeof val === "string") return val
  return JSON.stringify(val, null, 2)
}

const Section = ({ label, children }) => (
  <div className="border border-zinc-800 rounded-xl p-5">
    <p className="text-emerald-400 text-xs font-mono uppercase tracking-widest mb-3">
      {label}
    </p>
    {children}
  </div>
)

export default function StrategyResult({ results, onReset }) {
  const { strategy, channels, content_plan, schedule, content } = results

  const canaux = Array.isArray(strategy.canaux) ? strategy.canaux : []
  const idees = Array.isArray(strategy.idees_contenu) ? strategy.idees_contenu : []

  return (
    <div className="min-h-screen bg-zinc-950 px-4 py-12">
      <div className="max-w-2xl mx-auto">

        {/* Header */}
        <div className="mb-8 flex items-start justify-between">
          <div>
            <p className="text-emerald-400 text-xs font-mono uppercase tracking-widest mb-2">
              Campagne générée
            </p>
            <h1 className="text-white text-3xl font-bold">
              Ton plan marketing complet
            </h1>
          </div>
          <button onClick={onReset} className="text-zinc-500 hover:text-white text-sm transition-colors mt-1">
            ← Nouveau brief
          </button>
        </div>

        <div className="space-y-4">

          {/* STRATÉGIE */}
          <p className="text-emerald-400 text-xs font-mono uppercase tracking-widest mt-6">
            — Stratégie —
          </p>

          <Section label="Positionnement">
            <p className="text-zinc-300 text-sm leading-relaxed">{toString(strategy.positionnement)}</p>
          </Section>

          <Section label="Cible détaillée">
            <p className="text-zinc-300 text-sm leading-relaxed whitespace-pre-wrap">{toString(strategy.cible_detaillee)}</p>
          </Section>

          <Section label="Angle marketing">
            <p className="text-zinc-300 text-sm leading-relaxed">{toString(strategy.angle_marketing)}</p>
          </Section>

          <Section label="Canaux recommandés">
            <div className="flex flex-wrap gap-2">
              {canaux.map((canal, i) => (
                <span key={i} className="bg-zinc-900 border border-zinc-700 text-zinc-300 text-xs px-3 py-1.5 rounded-full">
                  {toString(canal)}
                </span>
              ))}
            </div>
          </Section>

          <Section label="Idées de contenu">
            <div className="space-y-3">
              {idees.map((idee, i) => (
                <div key={i} className="flex gap-3">
                  <span className="text-emerald-400 font-mono text-xs mt-0.5">{String(i + 1).padStart(2, "0")}</span>
                  <p className="text-zinc-300 text-sm leading-relaxed">{toString(idee)}</p>
                </div>
              ))}
            </div>
          </Section>

          <Section label="Répartition budget">
            <div className="grid grid-cols-3 gap-3">
              {Object.entries(strategy.budget_repartition || {}).map(([key, val]) => (
                <div key={key} className="bg-zinc-900 rounded-lg p-3">
                  <p className="text-zinc-500 text-xs capitalize mb-1">{key.replace(/_/g, " ")}</p>
                  <p className="text-white text-sm font-semibold">{toString(val)}</p>
                </div>
              ))}
            </div>
          </Section>

          {/* CANAUX */}
          <p className="text-emerald-400 text-xs font-mono uppercase tracking-widest mt-6">
            — Canaux sélectionnés —
          </p>

          <Section label="Canaux principaux">
            <div className="flex flex-wrap gap-2">
              {(channels.canaux_principaux || []).map((c, i) => (
                <span key={i} className="bg-emerald-900 border border-emerald-700 text-emerald-300 text-xs px-3 py-1.5 rounded-full">
                  {c}
                </span>
              ))}
            </div>
          </Section>

          <Section label="Budget par canal">
            <div className="grid grid-cols-3 gap-3">
              {Object.entries(channels.budget_par_canal || {}).map(([key, val]) => (
                <div key={key} className="bg-zinc-900 rounded-lg p-3">
                  <p className="text-zinc-500 text-xs capitalize mb-1">{key.replace(/_/g, " ")}</p>
                  <p className="text-white text-sm font-semibold">{toString(val)}</p>
                </div>
              ))}
            </div>
          </Section>

          {/* PLANNING CONTENU */}
          <p className="text-emerald-400 text-xs font-mono uppercase tracking-widest mt-6">
            — Planning de contenu —
          </p>

          <Section label="Plan hebdomadaire">
            <div className="space-y-3">
              {Object.entries(content_plan.plan_hebdomadaire || {}).map(([jour, actions]) => (
                <div key={jour} className="flex gap-3">
                  <span className="text-emerald-400 font-mono text-xs w-20 mt-0.5 capitalize">{jour}</span>
                  <div className="flex flex-wrap gap-2">
                    {(Array.isArray(actions) ? actions : [actions]).map((a, i) => (
                      <span key={i} className="bg-zinc-900 text-zinc-300 text-xs px-2 py-1 rounded">{toString(a)}</span>
                    ))}
                  </div>
                </div>
              ))}
            </div>
          </Section>

          <Section label="Formats recommandés">
            <div className="flex flex-wrap gap-2">
              {(content_plan.formats_recommandes || []).map((f, i) => (
                <span key={i} className="bg-zinc-900 border border-zinc-700 text-zinc-300 text-xs px-3 py-1.5 rounded-full">{f}</span>
              ))}
            </div>
          </Section>

          {/* SCHEDULER */}
          <p className="text-emerald-400 text-xs font-mono uppercase tracking-widest mt-6">
            — Calendrier de publication —
          </p>

          <Section label="Horaires optimaux">
            <div className="space-y-3">
              {Object.entries(schedule.horaires_optimaux || {}).map(([plateforme, heures]) => (
                <div key={plateforme} className="flex gap-3">
                  <span className="text-emerald-400 font-mono text-xs w-24 mt-0.5 capitalize">{plateforme}</span>
                  <div className="flex flex-wrap gap-2">
                    {(Array.isArray(heures) ? heures : [heures]).map((h, i) => (
                      <span key={i} className="bg-zinc-900 text-zinc-300 text-xs px-2 py-1 rounded">{toString(h)}</span>
                    ))}
                  </div>
                </div>
              ))}
            </div>
          </Section>

          <Section label="Conseils timing">
            <div className="space-y-2">
              {(schedule.conseils_timing || []).map((conseil, i) => (
                <div key={i} className="flex gap-3">
                  <span className="text-emerald-400 font-mono text-xs mt-0.5">→</span>
                  <p className="text-zinc-300 text-sm">{toString(conseil)}</p>
                </div>
              ))}
            </div>
          </Section>

          {/* CONTENU DARIJA */}
          <p className="text-emerald-400 text-xs font-mono uppercase tracking-widest mt-6">
            — Contenu Darija/FR —
          </p>

          <Section label="Post Facebook / Instagram">
            <p className="text-zinc-300 text-sm leading-relaxed whitespace-pre-wrap">{toString(content.facebook_post?.texte)}</p>
            <div className="flex flex-wrap gap-2 mt-3">
              {content.facebook_post?.hashtags?.map((tag, i) => (
                <span key={i} className="text-emerald-400 text-xs font-mono">#{toString(tag)}</span>
              ))}
            </div>
            <p className="text-zinc-500 text-xs mt-3 italic">💡 {toString(content.facebook_post?.conseil)}</p>
          </Section>

          <Section label="Script TikTok / Reels">
            <div className="space-y-3">
              <div>
                <p className="text-zinc-500 text-xs font-mono uppercase mb-1">Hook</p>
                <p className="text-zinc-300 text-sm">{toString(content.tiktok_script?.hook)}</p>
              </div>
              <div>
                <p className="text-zinc-500 text-xs font-mono uppercase mb-1">Script</p>
                <p className="text-zinc-300 text-sm leading-relaxed whitespace-pre-wrap">{toString(content.tiktok_script?.contenu)}</p>
              </div>
              <div>
                <p className="text-zinc-500 text-xs font-mono uppercase mb-1">Call to action</p>
                <p className="text-emerald-400 text-sm">{toString(content.tiktok_script?.cta)}</p>
              </div>
            </div>
          </Section>

          <Section label="Message WhatsApp">
            <p className="text-zinc-300 text-sm leading-relaxed whitespace-pre-wrap">{toString(content.whatsapp_message?.texte)}</p>
            <p className="text-zinc-500 text-xs mt-3 italic">💡 {toString(content.whatsapp_message?.conseil)}</p>
          </Section>

        </div>
      </div>
    </div>
  )
}