import { useState, useEffect } from "react"
import { getHistory } from "../api/strategy"

export default function Dashboard({ onNewCampaign, onHistory, onOpenChat, userEmail }) {
  const [history, setHistory] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    getHistory()
      .then(data => setHistory(data || []))
      .catch(() => setHistory([]))
      .finally(() => setLoading(false))
  }, [])

  const totalCampaigns = history.length

  const topSector = history.length > 0
    ? (() => {
        const counts = {}
        history.forEach(b => { counts[b.secteur] = (counts[b.secteur] || 0) + 1 })
        return Object.entries(counts).sort((a, b) => b[1] - a[1])[0]?.[0]
      })()
    : null

  const lastDate = history.length > 0
    ? new Date(history[0].created_at).toLocaleDateString("fr-FR", { day: "numeric", month: "long" })
    : null

  const displayName = (() => {
    if (!userEmail) return "toi"
    const local = userEmail.split("@")[0]
    const name  = local.split(".")[0].split("_")[0]
    return name.charAt(0).toUpperCase() + name.slice(1)
  })()

  return (
    <div className="min-h-screen px-6 pt-24 pb-12" style={{ fontFamily: "'Inter', sans-serif" }}>
      <div className="max-w-5xl mx-auto">

        {/* Header */}
        <div className="mb-10">
          <h1 className="font-extrabold text-white mb-2" style={{ fontSize: "clamp(1.8rem, 4vw, 2.4rem)", letterSpacing: "-0.02em" }}>
            Bonjour {displayName} 👋
          </h1>
          <p style={{ color: "#849495" }}>Que veux-tu faire aujourd'hui ?</p>
        </div>

        {/* Stats */}
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 mb-10">
          {loading
            ? [0, 1, 2].map(i => (
                <div key={i} className="p-5 rounded-2xl" style={{ background: "rgba(255,255,255,0.03)", border: "1px solid rgba(255,255,255,0.07)", height: "96px", animation: "db-pulse 1.4s ease-in-out infinite" }} />
              ))
            : [
                { icon: "📊", label: "Campagnes générées",   value: String(totalCampaigns),          accent: "#00dbe9" },
                { icon: "🏆", label: "Secteur le plus utilisé", value: topSector || "—",              accent: "#7000ff" },
                { icon: "📅", label: "Dernière campagne",    value: lastDate || "Aucune encore",     accent: "#00dbe9" },
              ].map((stat, i) => (
                <div key={i} className="p-5 rounded-2xl" style={{ background: "rgba(255,255,255,0.03)", border: "1px solid rgba(255,255,255,0.07)" }}>
                  <div className="text-2xl mb-2">{stat.icon}</div>
                  <div className="text-xs mb-1 uppercase" style={{ color: "#546668", fontFamily: "'Space Grotesk',monospace", letterSpacing: "0.1em" }}>{stat.label}</div>
                  <div className="text-xl font-bold truncate" style={{ color: stat.accent }}>{stat.value}</div>
                </div>
              ))}
        </div>

        {/* Quick actions */}
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-6 mb-10">
          <button
            onClick={onNewCampaign}
            className="group p-6 rounded-2xl text-left transition-all duration-200 hover:-translate-y-1"
            style={{
              background: "linear-gradient(135deg,rgba(0,219,233,0.12),rgba(112,0,255,0.12))",
              border: "1px solid rgba(0,219,233,0.25)",
              cursor: "pointer",
              boxShadow: "0 4px 20px rgba(0,219,233,0.06)",
            }}
          >
            <div className="text-4xl mb-4">➕</div>
            <h3 className="text-xl font-extrabold text-white mb-2">Nouvelle campagne</h3>
            <p className="text-sm mb-4" style={{ color: "#849495" }}>
              Génère une stratégie complète en quelques minutes
            </p>
            <div className="inline-flex items-center gap-1 text-sm font-semibold" style={{ color: "#00dbe9" }}>
              Commencer
              <span className="group-hover:translate-x-1 transition-transform inline-block">→</span>
            </div>
          </button>

          <button
            onClick={onHistory}
            className="group p-6 rounded-2xl text-left transition-all duration-200 hover:-translate-y-1"
            style={{
              background: "rgba(255,255,255,0.03)",
              border: "1px solid rgba(0,219,233,0.15)",
              cursor: "pointer",
            }}
          >
            <div className="text-4xl mb-4">📚</div>
            <h3 className="text-xl font-extrabold text-white mb-2">Mes campagnes</h3>
            <p className="text-sm mb-4" style={{ color: "#849495" }}>
              Consulte et gère tes campagnes précédentes
            </p>
            <div className="inline-flex items-center gap-1 text-sm font-semibold" style={{ color: "#00dbe9" }}>
              Voir l'historique
              <span className="group-hover:translate-x-1 transition-transform inline-block">→</span>
            </div>
          </button>
        </div>

        {/* Recent campaigns */}
        {!loading && history.length > 0 && (
          <div className="mb-10">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-lg font-bold text-white">Récentes</h2>
              <button
                onClick={onHistory}
                className="text-sm transition-opacity hover:opacity-70"
                style={{ color: "#00dbe9", background: "none", border: "none", cursor: "pointer" }}
              >
                Voir tout →
              </button>
            </div>
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
              {history.slice(0, 3).map(brief => (
                <div
                  key={brief.id}
                  onClick={onHistory}
                  className="p-4 rounded-xl cursor-pointer transition-all duration-200 hover:-translate-y-0.5"
                  style={{
                    background: "rgba(255,255,255,0.03)",
                    border: "1px solid rgba(255,255,255,0.07)",
                  }}
                  onMouseEnter={e => e.currentTarget.style.borderColor = "rgba(0,219,233,0.2)"}
                  onMouseLeave={e => e.currentTarget.style.borderColor = "rgba(255,255,255,0.07)"}
                >
                  <div className="flex justify-between items-start mb-3">
                    <span className="text-xs px-2 py-0.5 rounded" style={{ background: "rgba(0,219,233,0.1)", color: "#00dbe9", fontFamily: "'Space Grotesk',monospace" }}>
                      {brief.secteur}
                    </span>
                    <span className="text-xs" style={{ color: "#546668" }}>
                      {new Date(brief.created_at).toLocaleDateString("fr-FR", { day: "numeric", month: "short" })}
                    </span>
                  </div>
                  <h3 className="text-sm font-bold text-white mb-1 truncate">{brief.nom_business || brief.secteur}</h3>
                  <p className="text-xs truncate" style={{ color: "#546668" }}>{brief.ville}</p>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Empty state */}
        {!loading && history.length === 0 && (
          <div className="mb-10 text-center py-12 rounded-2xl" style={{ background: "rgba(255,255,255,0.02)", border: "1px solid rgba(255,255,255,0.05)" }}>
            <p className="text-sm mb-4" style={{ color: "#849495" }}>Tu n'as pas encore de campagne.</p>
            <button onClick={onNewCampaign} className="px-5 py-2.5 rounded-full text-sm font-semibold transition-all"
              style={{ background: "linear-gradient(135deg, #00dbe9, #7000ff)", color: "#fff", border: "none", cursor: "pointer" }}>
              Créer ma première campagne →
            </button>
          </div>
        )}

        {/* Chatbot teaser */}
        <div
          className="p-5 rounded-2xl flex items-center justify-between gap-4 flex-wrap"
          style={{ background: "rgba(112,0,255,0.06)", border: "1px solid rgba(112,0,255,0.15)" }}
        >
          <div className="flex items-center gap-4">
            <div className="w-10 h-10 rounded-full flex items-center justify-center font-bold text-sm shrink-0"
              style={{ background: "linear-gradient(135deg, #00dbe9, #7000ff)", color: "#fff" }}>
              D
            </div>
            <div>
              <div className="text-sm font-bold text-white">💬 Dali est là pour t'aider</div>
              <div className="text-xs" style={{ color: "#849495" }}>Pose une question marketing à ton assistant IA</div>
            </div>
          </div>
          <button
            onClick={onOpenChat}
            className="shrink-0 px-4 py-2 rounded-full text-sm font-semibold transition-all hover:opacity-80"
            style={{ background: "linear-gradient(135deg, #00dbe9, #7000ff)", color: "#fff", border: "none", cursor: "pointer" }}
          >
            Ouvrir Dali →
          </button>
        </div>

      </div>

      <style>{`
        @keyframes db-pulse { 0%,100%{opacity:1} 50%{opacity:0.4} }
      `}</style>
    </div>
  )
}
