import { useState } from "react";
import { generateContent } from "../api/strategy";

// 🧠 Concept — helper universel qui convertit n'importe quelle
// valeur Mistral en string affichable, même si c'est un objet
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
);

export default function StrategyResult({ strategy, onReset }) {
  const canaux = Array.isArray(strategy.canaux) ? strategy.canaux : [];
  const idees = Array.isArray(strategy.idees_contenu) ? strategy.idees_contenu : [];
  const [content, setContent] = useState(null);
  const [loadingContent, setLoadingContent] = useState(false);

  const handleCopywrite = async () => {
    setLoadingContent(true);
    try {
      const result = await generateContent(strategy);
      setContent(result);
    } catch (err) {
      console.error(err);
    } finally {
      setLoadingContent(false);
    }
  };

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
              {toString(strategy.positionnement)}
            </p>
          </Section>

          {/* Cible */}
          <Section label="Cible détaillée">
            <p className="text-zinc-300 text-sm leading-relaxed whitespace-pre-wrap">
              {toString(strategy.cible_detaillee)}
            </p>
          </Section>

          {/* Angle marketing */}
          <Section label="Angle marketing">
            <p className="text-zinc-300 text-sm leading-relaxed">
              {toString(strategy.angle_marketing)}
            </p>
          </Section>

          {/* Ton */}
          <Section label="Ton de communication">
            <p className="text-zinc-300 text-sm leading-relaxed whitespace-pre-wrap">
              {toString(strategy.ton)}
            </p>
          </Section>

          {/* Timing */}
          <Section label="Timing">
            <p className="text-zinc-300 text-sm leading-relaxed whitespace-pre-wrap">
              {toString(strategy.timing)}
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
                  {toString(canal)}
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
                    {toString(idee)}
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
                  <p className="text-white text-sm font-semibold">
                    {toString(val)}
                  </p>
                </div>
              ))}
            </div>
          </Section>

          {/* Bouton Copywriter */}
          {!content && (
            <button
              onClick={handleCopywrite}
              disabled={loadingContent}
              className="w-full border border-emerald-500 text-emerald-400 hover:bg-emerald-500 hover:text-black font-bold py-3 rounded-lg transition-colors text-sm tracking-wide"
            >
              {loadingContent
                ? "Génération du contenu..."
                : "✍️ Générer le contenu Darija/FR →"}
            </button>
          )}

          {/* Résultats Copywriter */}
          {content && (
            <div className="space-y-4 mt-2">

              <Section label="📘 Post Facebook / Instagram">
                <p className="text-zinc-300 text-sm leading-relaxed whitespace-pre-wrap">
                  {toString(content.facebook_post?.texte)}
                </p>
                <div className="flex flex-wrap gap-2 mt-3">
                  {content.facebook_post?.hashtags?.map((tag, i) => (
                    <span key={i} className="text-emerald-400 text-xs font-mono">
                      #{toString(tag)}
                    </span>
                  ))}
                </div>
                <p className="text-zinc-500 text-xs mt-3 italic">
                  💡 {toString(content.facebook_post?.conseil)}
                </p>
              </Section>

              <Section label="🎵 Script TikTok / Reels">
                <div className="space-y-3">
                  <div>
                    <p className="text-zinc-500 text-xs font-mono uppercase mb-1">
                      Hook (3 premières secondes)
                    </p>
                    <p className="text-zinc-300 text-sm">
                      {toString(content.tiktok_script?.hook)}
                    </p>
                  </div>
                  <div>
                    <p className="text-zinc-500 text-xs font-mono uppercase mb-1">
                      Script
                    </p>
                    <p className="text-zinc-300 text-sm leading-relaxed whitespace-pre-wrap">
                      {toString(content.tiktok_script?.contenu)}
                    </p>
                  </div>
                  <div>
                    <p className="text-zinc-500 text-xs font-mono uppercase mb-1">
                      Call to action
                    </p>
                    <p className="text-emerald-400 text-sm">
                      {toString(content.tiktok_script?.cta)}
                    </p>
                  </div>
                  <p className="text-zinc-500 text-xs italic">
                    🎵 {toString(content.tiktok_script?.musique_suggeree)}
                  </p>
                </div>
              </Section>

              <Section label="💬 Message WhatsApp">
                <p className="text-zinc-300 text-sm leading-relaxed whitespace-pre-wrap">
                  {toString(content.whatsapp_message?.texte)}
                </p>
                <p className="text-zinc-500 text-xs mt-3 italic">
                  💡 {toString(content.whatsapp_message?.conseil)}
                </p>
              </Section>

            </div>
          )}

        </div>
      </div>
    </div>
  );
}