import { useState, useEffect } from "react"
import { getHistory, deleteStrategy } from "../api/strategy"
import StrategyResult from "./StrategyResult"

function MeshBackground() {
  return (
    <div className="fixed inset-0 -z-10 overflow-hidden">
      <div className="absolute inset-0" style={{ background: "#0b1326" }} />
      <div className="absolute rounded-full blur-3xl opacity-20" style={{ width: "600px", height: "600px", background: "radial-gradient(circle, #00f0ff 0%, transparent 70%)", top: "-120px", left: "-120px", animation: "orbFloat1 20s ease-in-out infinite" }} />
      <div className="absolute rounded-full blur-3xl opacity-15" style={{ width: "500px", height: "500px", background: "radial-gradient(circle, #7000ff 0%, transparent 70%)", bottom: "5%", right: "-80px", animation: "orbFloat2 25s ease-in-out infinite" }} />
      <div className="absolute rounded-full blur-3xl opacity-10" style={{ width: "350px", height: "350px", background: "radial-gradient(circle, #f4ccff 0%, transparent 70%)", top: "50%", left: "50%", animation: "orbFloat3 18s ease-in-out infinite" }} />
      <style>{`
        @keyframes orbFloat1 { 0%,100% { transform:translate(0,0) scale(1); } 33% { transform:translate(60px,40px) scale(1.05); } 66% { transform:translate(-30px,80px) scale(0.95); } }
        @keyframes orbFloat2 { 0%,100% { transform:translate(0,0) scale(1); } 40% { transform:translate(-80px,-50px) scale(1.08); } 70% { transform:translate(40px,30px) scale(0.92); } }
        @keyframes orbFloat3 { 0%,100% { transform:translate(0,0) scale(1); } 50% { transform:translate(-60px,60px) scale(1.1); } }
      `}</style>
    </div>
  )
}

export default function HistoryScreen({ onBack }) {
  const [history, setHistory] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [selectedBrief, setSelectedBrief] = useState(null)
  const [deletingId, setDeletingId] = useState(null)

  useEffect(() => {
    async function fetchHistory() {
      try {
        const data = await getHistory()
        setHistory(data)
      } catch (err) {
        setError(err.message)
      } finally {
        setLoading(false)
      }
    }
    fetchHistory()
  }, [])

  const handleDelete = async (e, briefId) => {
    e.stopPropagation()
    if (!confirm("Voulez-vous vraiment supprimer cette stratégie ?")) return
    setDeletingId(briefId)
    try {
      await deleteStrategy(briefId)
      setHistory(history.filter(b => b.id !== briefId))
    } catch (err) {
      alert("Erreur lors de la suppression")
    } finally {
      setDeletingId(null)
    }
  }

  if (selectedBrief) {
    const results = selectedBrief.full_strategy || {
      strategy: selectedBrief.strategy,
      channels: {},
      content_plan: {},
      schedule: {},
      content: {},
      research: {}
    }
    return (
      <div className="relative z-10 w-full max-w-5xl mx-auto pt-20 pb-10 px-4">
        <button
          onClick={() => setSelectedBrief(null)}
          className="mb-6 px-4 py-2 rounded-full text-sm font-semibold transition-all hover:bg-white/10"
          style={{ background: "rgba(255,255,255,0.05)", border: "1px solid rgba(255,255,255,0.1)", color: "#849495" }}
        >
          ← Retour à l'historique
        </button>
        <StrategyResult
          results={results}
          brief={selectedBrief}
          onReset={() => setSelectedBrief(null)}
          hideNewBriefButton={true}
        />
      </div>
    )
  }

  return (
    <>
      <MeshBackground />
      <div className="relative z-10 w-full max-w-5xl mx-auto pt-20 pb-10 px-4" style={{ fontFamily: "'Inter', sans-serif" }}>
        <div className="flex items-center justify-between mb-10">
          <div>
            <h1 className="text-3xl font-extrabold text-white mb-2 tracking-tight">Mon Historique</h1>
            <p className="text-sm" style={{ color: "#849495" }}>Retrouvez toutes vos stratégies générées.</p>
          </div>
          <button
            onClick={onBack}
            className="px-5 py-2 rounded-full text-sm font-semibold transition-all hover:opacity-80"
            style={{ background: "linear-gradient(135deg, rgba(0,219,233,0.1), rgba(112,0,255,0.1))", border: "1px solid rgba(0,219,233,0.3)", color: "#00dbe9" }}
          >
            + Nouveau Brief
          </button>
        </div>

        {loading && (
          <div className="text-center py-20" style={{ color: "#849495" }}>
            Chargement de l'historique...
          </div>
        )}

        {error && (
          <div className="p-4 rounded-xl text-center" style={{ background: "rgba(255,60,60,0.1)", border: "1px solid rgba(255,60,60,0.2)", color: "#ff6b6b" }}>
            {error}
          </div>
        )}

        {!loading && !error && history.length === 0 && (
          <div className="text-center py-20 rounded-2xl" style={{ background: "rgba(255,255,255,0.02)", border: "1px solid rgba(255,255,255,0.05)" }}>
            <p style={{ color: "#849495" }}>Vous n'avez pas encore généré de stratégie.</p>
          </div>
        )}

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {history.map((brief) => (
            <div
              key={brief.id}
              className="p-5 rounded-2xl cursor-pointer transition-all hover:-translate-y-1 group relative"
              style={{
                background: "rgba(255,255,255,0.03)",
                border: "1px solid rgba(255,255,255,0.07)",
                boxShadow: "0 10px 30px rgba(0,0,0,0.2)"
              }}
              onClick={() => setSelectedBrief(brief)}
            >
              {/* Bouton supprimer */}
              <button
                onClick={(e) => handleDelete(e, brief.id)}
                disabled={deletingId === brief.id}
                className="absolute top-3 right-3 opacity-0 group-hover:opacity-100 transition-all duration-200 w-7 h-7 rounded-full flex items-center justify-center"
                style={{
                  background: "rgba(255,60,60,0.15)",
                  border: "1px solid rgba(255,60,60,0.3)",
                  color: "#ff6b6b",
                  fontSize: "12px"
                }}
                title="Supprimer"
              >
                {deletingId === brief.id ? "..." : "✕"}
              </button>

              <div className="flex justify-between items-start mb-4">
                <span className="text-xs uppercase tracking-widest px-2 py-1 rounded-md" style={{ background: "rgba(0,219,233,0.1)", color: "#00dbe9", fontFamily: "'Space Grotesk', monospace" }}>
                  {brief.secteur}
                </span>
                <span className=" text-xs mr-8 ml-5" style={{ color: "#546668" }}>
                  {new Date(brief.created_at).toLocaleDateString('fr-FR', { day: 'numeric', month: 'short', year: 'numeric' })}
                </span>
              </div>

              <h3 className="text-lg font-bold text-white mb-1 group-hover:text-[#00dbe9] transition-colors">{brief.nom_business || brief.secteur}</h3>
              <p className="text-xs mb-3" style={{ color: "#546668" }}>{brief.ville}</p>

              <div className="flex flex-col gap-2 mb-4">
                <div className="text-sm">
                  <span style={{ color: "#849495" }}>Cible : </span>
                  <span className="text-white line-clamp-1">{brief.cible}</span>
                </div>
                <div className="text-sm">
                  <span style={{ color: "#849495" }}>Budget : </span>
                  <span className="text-white">{brief.budget} DZD</span>
                </div>
              </div>

              <p className="text-xs line-clamp-3" style={{ color: "#546668" }}>
                {brief.objectif}
              </p>
            </div>
          ))}
        </div>
      </div>
    </>
  )
}