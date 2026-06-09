import { useState, useEffect } from "react"
import BriefForm      from "./components/BriefForm"
import StrategyResult  from "./components/StrategyResult"
import AuthScreen      from "./components/AuthScreen"
import HistoryScreen   from "./components/HistoryScreen"
import LandingPage     from "./components/LandingPage"
import Dashboard       from "./components/Dashboard"
import ChatBot         from "./components/ChatBot"
import { logout }      from "./api/auth"
import { generateCampaign } from "./api/strategy"

function MeshBackground() {
  return (
    <div className="fixed inset-0 -z-10 overflow-hidden">
      <div className="absolute inset-0" style={{ background: "#0b1326" }} />
      <div className="absolute rounded-full blur-3xl opacity-20" style={{ width: "600px", height: "600px", background: "radial-gradient(circle, #00f0ff 0%, transparent 70%)", top: "-120px", left: "-120px", animation: "orbFloat1 20s ease-in-out infinite" }} />
      <div className="absolute rounded-full blur-3xl opacity-15" style={{ width: "500px", height: "500px", background: "radial-gradient(circle, #7000ff 0%, transparent 70%)", bottom: "5%", right: "-80px", animation: "orbFloat2 25s ease-in-out infinite" }} />
      <div className="absolute rounded-full blur-3xl opacity-10" style={{ width: "350px", height: "350px", background: "radial-gradient(circle, #f4ccff 0%, transparent 70%)", top: "50%", left: "50%", animation: "orbFloat3 18s ease-in-out infinite" }} />
      <style>{`
        @keyframes orbFloat1 { 0%,100%{transform:translate(0,0)scale(1)} 33%{transform:translate(60px,40px)scale(1.05)} 66%{transform:translate(-30px,80px)scale(0.95)} }
        @keyframes orbFloat2 { 0%,100%{transform:translate(0,0)scale(1)} 40%{transform:translate(-80px,-50px)scale(1.08)} 70%{transform:translate(40px,30px)scale(0.92)} }
        @keyframes orbFloat3 { 0%,100%{transform:translate(0,0)scale(1)} 50%{transform:translate(-60px,60px)scale(1.1)} }
      `}</style>
    </div>
  )
}

const STEPS = [
  "🔍 Analyse du marché algérien...",
  "📊 Génération de la stratégie...",
  "📱 Sélection des canaux...",
  "📅 Planification du contenu...",
  "⏰ Programmation des horaires...",
  "✍️ Génération du contenu Darija...",
  "💾 Finalisation...",
]

function LoadingScreen({ step }) {
  const stepIndex = STEPS.indexOf(step)
  const progress  = stepIndex === -1 ? 0 : Math.round(((stepIndex + 1) / STEPS.length) * 100)
  return (
    <>
      <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&family=Space+Grotesk:wght@400;600&display=swap" rel="stylesheet" />
      <MeshBackground />
      <div className="fixed inset-0 flex flex-col items-center justify-center px-6" style={{ fontFamily: "'Inter', sans-serif" }}>
        <div className="relative mb-10" style={{ width: "140px", height: "140px" }}>
          <style>{`
            @keyframes spinCW  { to { transform:rotate(360deg); } }
            @keyframes spinCCW { to { transform:rotate(-360deg); } }
            @keyframes corePulse { 0%,100%{transform:scale(1);opacity:1} 50%{transform:scale(0.6);opacity:0.4} }
          `}</style>
          <div className="absolute inset-0 rounded-full" style={{ border:"1.5px solid rgba(0,219,233,0.12)", borderTopColor:"#00dbe9", borderRightColor:"rgba(0,219,233,0.5)", animation:"spinCW 2.4s linear infinite", filter:"drop-shadow(0 0 6px rgba(0,240,255,0.4))" }} />
          <div className="absolute rounded-full" style={{ inset:"14px", border:"1.5px solid rgba(112,0,255,0.12)", borderTopColor:"#7000ff", borderLeftColor:"rgba(112,0,255,0.5)", animation:"spinCCW 1.6s linear infinite", filter:"drop-shadow(0 0 5px rgba(112,0,255,0.4))" }} />
          <div className="absolute rounded-full" style={{ inset:"30px", border:"1.5px solid rgba(244,204,255,0.12)", borderTopColor:"#ecb2ff", borderRightColor:"rgba(236,178,255,0.4)", animation:"spinCW 1s linear infinite", filter:"drop-shadow(0 0 4px rgba(244,204,255,0.35))" }} />
          <div className="absolute rounded-full" style={{ inset:"50px", background:"radial-gradient(circle,#00f0ff 0%,#7000ff 100%)", boxShadow:"0 0 16px rgba(0,240,255,0.7),0 0 32px rgba(112,0,255,0.4)", animation:"corePulse 1.6s ease-in-out infinite" }} />
          <svg className="absolute inset-0" width="140" height="140" viewBox="0 0 140 140" style={{ animation:"spinCW 2.4s linear infinite" }}>
            <defs><linearGradient id="arcGrad" x1="0%" y1="0%" x2="100%" y2="0%"><stop offset="0%" stopColor="#00f0ff" stopOpacity="0" /><stop offset="100%" stopColor="#00f0ff" stopOpacity="0.6" /></linearGradient></defs>
            <path d="M70,4 A66,66 0 0,1 136,70" fill="none" stroke="url(#arcGrad)" strokeWidth="3" strokeLinecap="round" />
          </svg>
        </div>
        <p className="text-2xl font-extrabold mb-2 text-center" style={{ color:"#dbfcff", letterSpacing:"-0.02em" }}>Génération en cours</p>
        <p className="text-sm mb-10 text-center" style={{ fontFamily:"'Space Grotesk',monospace", color:"#849495", letterSpacing:"0.06em" }}>{step}</p>
        <div className="w-64">
          <div className="flex justify-between mb-2">
            <span className="text-xs" style={{ fontFamily:"'Space Grotesk',monospace", color:"#3b494b", letterSpacing:"0.08em" }}>PROGRESSION</span>
            <span className="text-xs font-semibold" style={{ fontFamily:"'Space Grotesk',monospace", color:"#00dbe9" }}>{progress}%</span>
          </div>
          <div className="rounded-full overflow-hidden" style={{ height:"3px", background:"rgba(255,255,255,0.06)" }}>
            <div className="h-full rounded-full" style={{ width:`${progress}%`, background:"linear-gradient(90deg,#00dbe9,#7000ff)", transition:"width 0.6s ease", boxShadow:"0 0 8px rgba(0,219,233,0.5)" }} />
          </div>
          <div className="flex justify-between mt-3">
            {STEPS.map((_, i) => (
              <div key={i} className="rounded-full transition-all duration-500" style={{ width:i<=stepIndex?"8px":"6px", height:i<=stepIndex?"8px":"6px", background:i<stepIndex?"#00dbe9":i===stepIndex?"#00f0ff":"rgba(255,255,255,0.1)", boxShadow:i===stepIndex?"0 0 8px rgba(0,240,255,0.8)":"none", marginTop:i<=stepIndex?"0":"1px" }} />
            ))}
          </div>
        </div>
      </div>
    </>
  )
}

function ErrorScreen({ error, onRetry }) {
  return (
    <>
      <MeshBackground />
      <div className="fixed inset-0 flex items-center justify-center px-6" style={{ fontFamily:"'Inter',sans-serif" }}>
        <div className="text-center">
          <div className="w-14 h-14 rounded-full flex items-center justify-center mx-auto mb-6" style={{ background:"rgba(255,60,60,0.1)", border:"1px solid rgba(255,60,60,0.2)" }}>
            <span style={{ color:"#ff6b6b", fontSize:"20px" }}>✕</span>
          </div>
          <p className="text-base mb-6" style={{ color:"#ff6b6b", fontFamily:"'Space Grotesk',monospace" }}>{error}</p>
          <button onClick={onRetry} className="px-6 py-2.5 rounded-full text-sm font-semibold transition-all duration-200" style={{ background:"rgba(255,255,255,0.05)", border:"1px solid rgba(255,255,255,0.1)", color:"#849495" }} onMouseEnter={e=>e.currentTarget.style.color="#dae2fd"} onMouseLeave={e=>e.currentTarget.style.color="#849495"}>
            ← Réessayer
          </button>
        </div>
      </div>
    </>
  )
}

export default function App() {
  const [isAuthenticated, setIsAuthenticated] = useState(false)
  const [showAuth,        setShowAuth]        = useState(false)
  const [showBriefForm,   setShowBriefForm]   = useState(false)
  const [showHistory,     setShowHistory]     = useState(false)
  const [chatTrigger,     setChatTrigger]     = useState(0)
  const [results,         setResults]         = useState(null)
  const [currentBrief,    setCurrentBrief]    = useState(null)
  const [loading,         setLoading]         = useState(false)
  const [loadingStep,     setLoadingStep]     = useState("")
  const [error,           setError]           = useState(null)
  const [userEmail,       setUserEmail]       = useState(() => localStorage.getItem("userEmail") || "")

  useEffect(() => {
    const token = localStorage.getItem("token")
    if (token) {
      setIsAuthenticated(true)
      setUserEmail(localStorage.getItem("userEmail") || "")
    }
  }, [])

  const handleAuthSuccess = () => {
    setUserEmail(localStorage.getItem("userEmail") || "")
    setIsAuthenticated(true)
    setShowAuth(false)
  }

  const nav = {
    dashboard: () => { setResults(null); setShowHistory(false); setShowBriefForm(false); setError(null) },
    history:   () => { setResults(null); setShowHistory(true);  setShowBriefForm(false); setError(null) },
    newBrief:  () => { setResults(null); setShowHistory(false); setShowBriefForm(true);  setError(null) },
  }

  const handleSubmit = async (brief) => {
    setCurrentBrief(brief)
    setLoading(true)
    setError(null)

    let stepIndex = 0
    setLoadingStep(STEPS[0])
    const interval = setInterval(() => {
      stepIndex = Math.min(stepIndex + 1, STEPS.length - 1)
      setLoadingStep(STEPS[stepIndex])
    }, 8000)

    try {
      const data = await generateCampaign(brief)
      clearInterval(interval)
      setResults(data.results)
      setShowBriefForm(false)
    } catch {
      clearInterval(interval)
      setError("Erreur lors de la génération. Vérifie que le backend tourne.")
    } finally {
      setLoading(false)
      setLoadingStep("")
    }
  }

  // ── Not authenticated ─────────────────────────────────────────
  if (!isAuthenticated) {
    if (showAuth) {
      return (
        <AuthScreen
          onAuthSuccess={handleAuthSuccess}
          onBack={() => setShowAuth(false)}
        />
      )
    }
    return <LandingPage onStart={() => setShowAuth(true)} />
  }

  // ── Authenticated ─────────────────────────────────────────────
  const NavMenu = () => (
    <div className="fixed top-6 right-6 z-50 flex gap-3 flex-wrap justify-end">
      <button
        onClick={nav.dashboard}
        className="text-xs px-4 py-2 rounded-full transition-all"
        style={{ background:"rgba(255,255,255,0.05)", border:"1px solid rgba(255,255,255,0.08)", color:"#849495" }}
        onMouseEnter={e=>e.currentTarget.style.color="#dae2fd"}
        onMouseLeave={e=>e.currentTarget.style.color="#849495"}
      >
        Accueil
      </button>
      <button
        onClick={nav.newBrief}
        className="text-xs px-4 py-2 rounded-full transition-all"
        style={{ background:"rgba(0,219,233,0.1)", border:"1px solid rgba(0,219,233,0.2)", color:"#00dbe9" }}
        onMouseEnter={e=>e.currentTarget.style.background="rgba(0,219,233,0.15)"}
        onMouseLeave={e=>e.currentTarget.style.background="rgba(0,219,233,0.1)"}
      >
        + Campagne
      </button>
      <button
        onClick={nav.history}
        className="text-xs px-4 py-2 rounded-full transition-all"
        style={{ background:"rgba(255,255,255,0.05)", border:"1px solid rgba(255,255,255,0.08)", color:"#849495" }}
        onMouseEnter={e=>e.currentTarget.style.color="#dae2fd"}
        onMouseLeave={e=>e.currentTarget.style.color="#849495"}
      >
        Historique
      </button>
      <button
        onClick={() => { logout(); setIsAuthenticated(false); setShowAuth(false); setResults(null) }}
        className="text-xs px-4 py-2 rounded-full transition-all"
        style={{ background:"rgba(255,255,255,0.05)", border:"1px solid rgba(255,255,255,0.1)", color:"#849495" }}
        onMouseEnter={e=>e.currentTarget.style.color="#ff6b6b"}
        onMouseLeave={e=>e.currentTarget.style.color="#849495"}
      >
        Déconnexion
      </button>
    </div>
  )

  if (error) return (
    <>
      <NavMenu />
      <ErrorScreen error={error} onRetry={() => setError(null)} />
    </>
  )

  if (loading) return <LoadingScreen step={loadingStep} />

  if (showHistory) return (
    <>
      <MeshBackground />
      <NavMenu />
      <HistoryScreen onBack={nav.dashboard} />
      <ChatBot openTrigger={chatTrigger} />
    </>
  )

  if (results) return (
    <>
      <MeshBackground />
      <NavMenu />
      <StrategyResult
        results={results}
        brief={currentBrief || {}}
        onReset={nav.dashboard}
      />
      <ChatBot
        strategy={results?.strategy || {}}
        brief={currentBrief || {}}
        nomBusiness={currentBrief?.nom_business || "votre business"}
        openTrigger={chatTrigger}
      />
    </>
  )

  if (showBriefForm) return (
    <>
      <MeshBackground />
      <NavMenu />
      <BriefForm onSubmit={handleSubmit} loading={loading} />
      <ChatBot openTrigger={chatTrigger} />
    </>
  )

  // Default: Dashboard
  return (
    <>
      <MeshBackground />
      <NavMenu />
      <Dashboard
        onNewCampaign={nav.newBrief}
        onHistory={nav.history}
        onOpenChat={() => setChatTrigger(t => t + 1)}
        userEmail={userEmail}
      />
      <ChatBot openTrigger={chatTrigger} />
    </>
  )
}
