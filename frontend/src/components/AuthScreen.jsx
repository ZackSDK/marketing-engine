import { useState } from "react"
import { login, register } from "../api/auth"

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
        
        .glass-input {
          width: 100%;
          background: rgba(255,255,255,0.04);
          border: 1px solid rgba(255,255,255,0.1);
          color: #dae2fd;
          border-radius: 10px;
          padding: 12px 16px;
          font-size: 14px;
          font-family: 'Inter', sans-serif;
          outline: none;
          transition: border-color 0.2s, box-shadow 0.2s, background 0.2s;
          backdrop-filter: blur(8px);
          -webkit-backdrop-filter: blur(8px);
        }
        .glass-input::placeholder { color: #3b494b; }
        .glass-input:focus {
          border-color: rgba(0,240,255,0.5);
          box-shadow: 0 0 0 3px rgba(0,240,255,0.08), inset 0 1px 0 rgba(255,255,255,0.06);
          background: rgba(0,240,255,0.03);
        }

        .btn-primary {
          width: 100%;
          background: linear-gradient(135deg, #00dbe9, #7000ff);
          color: #fff;
          border: none;
          border-radius: 12px;
          padding: 14px 24px;
          font-size: 14px;
          font-weight: 700;
          font-family: 'Inter', sans-serif;
          letter-spacing: 0.04em;
          cursor: pointer;
          transition: opacity 0.2s, transform 0.15s;
          position: relative;
          overflow: hidden;
        }
        .btn-primary:hover:not(:disabled) { opacity: 0.88; transform: translateY(-1px); }
        .btn-primary:active:not(:disabled) { transform: scale(0.99); }
        .btn-primary:disabled {
          background: rgba(255,255,255,0.06);
          color: #3b494b;
          cursor: not-allowed;
        }
      `}</style>
    </div>
  )
}

export default function AuthScreen({ onAuthSuccess, onBack }) {
  const [isLogin, setIsLogin] = useState(true)
  const [email, setEmail] = useState("")
  const [password, setPassword] = useState("")
  const [error, setError] = useState(null)
  const [loading, setLoading] = useState(false)

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError(null)
    setLoading(true)

    try {
      if (isLogin) {
        const data = await login(email, password)
        localStorage.setItem("token", data.access_token)
        localStorage.setItem("userEmail", email)
        onAuthSuccess()
      } else {
        await register(email, password)
        const data = await login(email, password)
        localStorage.setItem("token", data.access_token)
        localStorage.setItem("userEmail", email)
        onAuthSuccess()
      }
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <>
      <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&family=Space+Grotesk:wght@400;600&display=swap" rel="stylesheet" />
      <MeshBackground />
      <div className="relative min-h-screen flex items-center justify-center px-4" style={{ fontFamily: "'Inter', sans-serif" }}>
        <div className="w-full max-w-md">
          
          <div className="text-center mb-10">
            {onBack && (
              <button
                onClick={onBack}
                className="mb-6 inline-flex items-center gap-1 text-sm transition-colors"
                style={{ color: "#546668", background: "none", border: "none", cursor: "pointer" }}
                onMouseEnter={e => e.currentTarget.style.color = "#849495"}
                onMouseLeave={e => e.currentTarget.style.color = "#546668"}
              >
                ← Retour
              </button>
            )}
            <p className="text-xs mb-4 uppercase tracking-widest" style={{ fontFamily: "'Space Grotesk', monospace", color: "#00dbe9", letterSpacing: "0.14em" }}>
              Marketing Engine DZ
            </p>
            <h1 className="text-4xl font-extrabold leading-tight mb-3" style={{ color: "#dbfcff", letterSpacing: "-0.02em" }}>
              {isLogin ? "Bon retour." : "Rejoins-nous."}
            </h1>
            <p className="text-sm" style={{ color: "#849495" }}>
              {isLogin ? "Connecte-toi pour retrouver tes stratégies." : "Crée un compte pour sauvegarder tes plans."}
            </p>
          </div>

          <div className="rounded-2xl p-6 md:p-8" style={{
            background: "rgba(255,255,255,0.03)",
            backdropFilter: "blur(24px)", WebkitBackdropFilter: "blur(24px)",
            border: "1px solid rgba(255,255,255,0.07)",
            boxShadow: "0 20px 40px rgba(0,0,0,0.4), inset 0 1px 0 rgba(255,255,255,0.06)",
          }}>
            <form onSubmit={handleSubmit} className="space-y-5">
              
              <div>
                <label className="block mb-2 text-xs uppercase tracking-widest" style={{ fontFamily: "'Space Grotesk', monospace", color: "#849495", letterSpacing: "0.1em" }}>
                  Email
                </label>
                <input
                  type="email"
                  placeholder="contact@entreprise.dz"
                  required
                  value={email}
                  onChange={e => setEmail(e.target.value)}
                  className="glass-input"
                />
              </div>

              <div>
                <label className="block mb-2 text-xs uppercase tracking-widest" style={{ fontFamily: "'Space Grotesk', monospace", color: "#849495", letterSpacing: "0.1em" }}>
                  Mot de passe
                </label>
                <input
                  type="password"
                  placeholder="••••••••"
                  required
                  value={password}
                  onChange={e => setPassword(e.target.value)}
                  className="glass-input"
                />
              </div>

              {error && (
                <div className="p-3 rounded-lg text-sm" style={{ background: "rgba(255,60,60,0.1)", border: "1px solid rgba(255,60,60,0.2)", color: "#ff6b6b" }}>
                  {error}
                </div>
              )}

              <button type="submit" disabled={loading} className="btn-primary mt-2">
                {loading ? "Chargement..." : (isLogin ? "Se connecter" : "Créer mon compte")}
              </button>

            </form>

            <div className="mt-6 text-center">
              <button 
                onClick={() => { setIsLogin(!isLogin); setError(null) }}
                className="text-sm transition-colors"
                style={{ color: "#849495", background: "none", border: "none", cursor: "pointer" }}
                onMouseEnter={e => e.currentTarget.style.color = "#00dbe9"}
                onMouseLeave={e => e.currentTarget.style.color = "#849495"}
              >
                {isLogin ? "Pas encore de compte ? S'inscrire" : "Déjà un compte ? Se connecter"}
              </button>
            </div>
          </div>

        </div>
      </div>
    </>
  )
}
