import { useState, useEffect, useRef } from "react"


// ── Particles canvas ──────────────────────────────────────────────
function ParticlesCanvas() {
  const ref = useRef(null)
  useEffect(() => {
    const canvas = ref.current
    if (!canvas) return
    const ctx = canvas.getContext("2d")
    let raf
    let pts = []

    const init = () => {
      canvas.width  = canvas.offsetWidth
      canvas.height = canvas.offsetHeight
      pts = Array.from({ length: 55 }, () => ({
        x:  Math.random() * canvas.width,
        y:  Math.random() * canvas.height,
        vx: (Math.random() - 0.5) * 0.35,
        vy: (Math.random() - 0.5) * 0.35,
        r:  Math.random() * 1.5 + 0.5,
      }))
    }

    const tick = () => {
      ctx.clearRect(0, 0, canvas.width, canvas.height)
      pts.forEach(p => {
        p.x += p.vx; p.y += p.vy
        if (p.x < 0 || p.x > canvas.width)  p.vx *= -1
        if (p.y < 0 || p.y > canvas.height) p.vy *= -1
      })
      for (let i = 0; i < pts.length; i++) {
        for (let j = i + 1; j < pts.length; j++) {
          const dx = pts[i].x - pts[j].x, dy = pts[i].y - pts[j].y
          const d = Math.sqrt(dx * dx + dy * dy)
          if (d < 150) {
            ctx.beginPath()
            ctx.strokeStyle = `rgba(0,219,233,${0.2 * (1 - d / 150)})`
            ctx.lineWidth = 0.6
            ctx.moveTo(pts[i].x, pts[i].y)
            ctx.lineTo(pts[j].x, pts[j].y)
            ctx.stroke()
          }
        }
      }
      pts.forEach(p => {
        ctx.beginPath()
        ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2)
        ctx.fillStyle = "rgba(0,219,233,0.7)"
        ctx.fill()
      })
      raf = requestAnimationFrame(tick)
    }

    init()
    tick()
    window.addEventListener("resize", init)
    return () => { cancelAnimationFrame(raf); window.removeEventListener("resize", init) }
  }, [])

  return (
    <canvas
      ref={ref}
      style={{ position: "absolute", inset: 0, width: "100%", height: "100%", opacity: 0.55 }}
    />
  )
}

// ── Scroll FadeIn wrapper ─────────────────────────────────────────
function FadeIn({ children, delay = 0, from = "bottom", className = "" }) {
  const ref = useRef(null)
  const [vis, setVis] = useState(false)
  useEffect(() => {
    const obs = new IntersectionObserver(
      ([e]) => { if (e.isIntersecting) setVis(true) },
      { threshold: 0.1 }
    )
    if (ref.current) obs.observe(ref.current)
    return () => obs.disconnect()
  }, [])
  const shifts = { bottom: "translateY(30px)", left: "translateX(-40px)", right: "translateX(40px)" }
  return (
    <div
      ref={ref}
      className={className}
      style={{
        opacity:    vis ? 1 : 0,
        transform:  vis ? "none" : shifts[from],
        transition: `opacity 0.6s ease-out ${delay}ms, transform 0.6s ease-out ${delay}ms`,
      }}
    >
      {children}
    </div>
  )
}

// ── Typewriter hook ───────────────────────────────────────────────
function useTypewriter(phrases, charMs = 75, pauseMs = 2200) {
  const [text, setText] = useState("")
  const pi   = useRef(0)
  const ci   = useRef(0)
  const del  = useRef(false)

  useEffect(() => {
    let timer
    const tick = () => {
      const phrase = phrases[pi.current]
      if (!del.current) {
        if (ci.current < phrase.length) {
          ci.current++
          setText(phrase.slice(0, ci.current))
          timer = setTimeout(tick, charMs)
        } else {
          timer = setTimeout(() => { del.current = true; tick() }, pauseMs)
        }
      } else {
        if (ci.current > 0) {
          ci.current--
          setText(phrase.slice(0, ci.current))
          timer = setTimeout(tick, charMs / 2)
        } else {
          del.current = false
          pi.current  = (pi.current + 1) % phrases.length
          timer = setTimeout(tick, 300)
        }
      }
    }
    timer = setTimeout(tick, 800)
    return () => clearTimeout(timer)
  }, []) // eslint-disable-line react-hooks/exhaustive-deps

  return text
}

// ── Animated chat demo ────────────────────────────────────────────
const DEMO_MSGS = [
  { role: "user", text: "J'ai une boutique de vêtements à Alger, par où commencer ?" },
  { role: "dali", text: "Pour ta boutique à Alger, Instagram + Facebook Marketplace sont tes meilleurs canaux. Heures de pointe : 12h-14h et 20h-23h. Budget recommandé : 15 000 DZD/mois. Je peux générer ta stratégie complète en 2 minutes 🚀" },
  { role: "user", text: "Quel type de contenu poster ?" },
  { role: "dali", text: "Reels nouvelles collections 3×/semaine, Stories sondages chaque jour, posts lifestyle avec influenceuses locales. Les Reels obtiennent 4× plus de reach en ce moment. Je te prépare un planning éditorial complet 📅" },
]

const sleep = ms => new Promise(r => setTimeout(r, ms))

function ChatPreview() {
  const [msgs,   setMsgs]   = useState([])
  const [typing, setTyping] = useState(false)

  useEffect(() => {
    let alive = true
    const run = async () => {
      while (alive) {
        setMsgs([])
        await sleep(600)
        for (let i = 0; i < DEMO_MSGS.length; i++) {
          if (!alive) return
          const msg = DEMO_MSGS[i]
          if (msg.role === "user") {
            setMsgs(m => [...m, { ...msg, id: i, done: true }])
            await sleep(1800)
          } else {
            setTyping(true)
            await sleep(900)
            if (!alive) return
            setTyping(false)
            setMsgs(m => [...m, { ...msg, id: i, text: "", done: false }])
            for (let c = 0; c < msg.text.length; c++) {
              if (!alive) return
              const partial = msg.text.slice(0, c + 1)
              setMsgs(m => m.map(x => x.id === i ? { ...x, text: partial } : x))
              await sleep(20)
            }
            setMsgs(m => m.map(x => x.id === i ? { ...x, done: true } : x))
            await sleep(2200)
          }
        }
        await sleep(2500)
      }
    }
    run()
    return () => { alive = false }
  }, [])

  return (
    <div className="max-w-lg mx-auto rounded-2xl overflow-hidden" style={{
      background: "rgba(255,255,255,0.03)",
      backdropFilter: "blur(24px)", WebkitBackdropFilter: "blur(24px)",
      border: "1px solid rgba(255,255,255,0.08)",
      boxShadow: "0 20px 60px rgba(0,0,0,0.5)",
    }}>
      {/* Window chrome */}
      <div className="flex items-center gap-3 px-4 py-3" style={{ background: "rgba(255,255,255,0.02)", borderBottom: "1px solid rgba(255,255,255,0.06)" }}>
        <div className="flex gap-1.5">
          <div className="w-3 h-3 rounded-full" style={{ background: "#ff5f56" }} />
          <div className="w-3 h-3 rounded-full" style={{ background: "#ffbd2e" }} />
          <div className="w-3 h-3 rounded-full" style={{ background: "#27c93f" }} />
        </div>
        <div className="flex items-center gap-2 ml-2">
          <div className="w-7 h-7 rounded-full flex items-center justify-center text-xs font-bold" style={{ background: "linear-gradient(135deg, #00dbe9, #7000ff)", color: "#fff" }}>D</div>
          <div>
            <div className="text-xs font-semibold text-white">Dali — Assistant IA</div>
            <div className="flex items-center gap-1">
              <div className="w-1.5 h-1.5 rounded-full" style={{ background: "#00dbe9", animation: "lp-pulse 2s infinite" }} />
              <span className="text-xs" style={{ color: "#00dbe9" }}>En ligne</span>
            </div>
          </div>
        </div>
      </div>

      {/* Messages */}
      <div className="p-4 space-y-3" style={{ minHeight: "220px" }}>
        {msgs.map(msg => (
          <div key={msg.id} className={`flex ${msg.role === "user" ? "justify-end" : "justify-start"}`}>
            {msg.role === "dali" && (
              <div className="w-6 h-6 rounded-full flex items-center justify-center text-xs font-bold mr-2 shrink-0 self-end mb-0.5" style={{ background: "linear-gradient(135deg, #00dbe9, #7000ff)", color: "#fff" }}>D</div>
            )}
            <div
              className="max-w-[82%] px-3 py-2 text-sm leading-relaxed"
              style={msg.role === "user" ? {
                background: "linear-gradient(135deg,rgba(0,219,233,0.18),rgba(112,0,255,0.18))",
                border: "1px solid rgba(0,219,233,0.25)",
                borderRadius: "16px 16px 4px 16px",
                color: "#dae2fd",
              } : {
                background: "rgba(255,255,255,0.05)",
                border: "1px solid rgba(255,255,255,0.08)",
                borderRadius: "16px 16px 16px 4px",
                color: "#c8d4e0",
              }}
            >
              {msg.text}
              {!msg.done && <span style={{ animation: "lp-blink 0.8s step-end infinite", color: "#00dbe9" }}>▋</span>}
            </div>
          </div>
        ))}
        {typing && (
          <div className="flex justify-start items-end gap-2">
            <div className="w-6 h-6 rounded-full flex items-center justify-center text-xs font-bold" style={{ background: "linear-gradient(135deg, #00dbe9, #7000ff)", color: "#fff" }}>D</div>
            <div className="px-3 py-2 rounded-2xl" style={{ background: "rgba(255,255,255,0.05)", border: "1px solid rgba(255,255,255,0.08)" }}>
              <span style={{ color: "#849495", letterSpacing: "2px" }}>●●●</span>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}

// ── Testimonials carousel ─────────────────────────────────────────
const TESTIMONIALS = [
  {
    name: "Karim B.", role: "Restaurateur, Oran", avatar: "K",
    text: "En 2 mois, mes réservations ont doublé. La stratégie était parfaitement adaptée à mon quartier et à ma clientèle. MIRA comprend vraiment le marché algérien.",
  },
  {
    name: "Yasmine D.", role: "Boutique Mode, Alger", avatar: "Y",
    text: "J'économise 50 000 DZD/mois comparé à mon ancienne agence, et les résultats sont encore meilleurs ! Le contenu généré colle parfaitement à ma clientèle.",
  },
  {
    name: "Amine T.", role: "Coach Fitness, Constantine", avatar: "A",
    text: "Dali répond à toutes mes questions marketing. C'est comme avoir un consultant disponible 24h/24. J'ai lancé 3 campagnes en une semaine.",
  },
]

function TestimonialsCarousel() {
  const [idx, setIdx] = useState(0)
  useEffect(() => {
    const t = setInterval(() => setIdx(i => (i + 1) % TESTIMONIALS.length), 4000)
    return () => clearInterval(t)
  }, [])
  const t = TESTIMONIALS[idx]
  return (
    <div className="max-w-xl mx-auto text-center">
      <div className="relative rounded-2xl p-8" style={{ background: "rgba(255,255,255,0.03)", border: "1px solid rgba(255,255,255,0.07)", minHeight: "190px", transition: "all 0.4s ease" }}>
        <div className="text-4xl mb-4" style={{ color: "#00dbe9", opacity: 0.35, lineHeight: 1 }}>"</div>
        <p className="text-base mb-6 leading-relaxed" style={{ color: "#c8d4e0" }}>{t.text}</p>
        <div className="flex items-center justify-center gap-3">
          <div className="w-10 h-10 rounded-full flex items-center justify-center font-bold" style={{ background: "linear-gradient(135deg, #00dbe9, #7000ff)", color: "#fff" }}>{t.avatar}</div>
          <div className="text-left">
            <div className="text-sm font-semibold text-white">{t.name}</div>
            <div className="text-xs" style={{ color: "#849495" }}>{t.role}</div>
          </div>
        </div>
      </div>
      <div className="flex justify-center gap-2 mt-4">
        {TESTIMONIALS.map((_, i) => (
          <button
            key={i}
            onClick={() => setIdx(i)}
            style={{
              height: "8px",
              width: i === idx ? "20px" : "8px",
              borderRadius: "4px",
              background: i === idx ? "#00dbe9" : "rgba(255,255,255,0.2)",
              border: "none", cursor: "pointer",
              transition: "all 0.3s",
            }}
          />
        ))}
      </div>
    </div>
  )
}

// ── Main LandingPage ──────────────────────────────────────────────
export default function LandingPage({ onStart }) {
  const heroPhrase = useTypewriter(
    ["en quelques minutes.", "pour le marché algérien.", "prête à publier.", "sans agence."],
    72,
    2400
  )

  const scrollToDemo = () => document.getElementById("lp-how")?.scrollIntoView({ behavior: "smooth" })

  return (
    <div style={{ background: "#0b1326", fontFamily: "'Inter', sans-serif", color: "#fff", overflowX: "hidden" }}>
      <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&family=Space+Grotesk:wght@400;600&display=swap" rel="stylesheet" />

      <style>{`
        @keyframes lp-blink  { 0%,100%{opacity:1} 50%{opacity:0} }
        @keyframes lp-pulse  { 0%,100%{opacity:1} 50%{opacity:0.4} }
        @keyframes lp-orb1   { 0%,100%{transform:translate(0,0)scale(1)} 33%{transform:translate(60px,40px)scale(1.05)} 66%{transform:translate(-30px,80px)scale(0.95)} }
        @keyframes lp-orb2   { 0%,100%{transform:translate(0,0)scale(1)} 40%{transform:translate(-80px,-50px)scale(1.08)} 70%{transform:translate(40px,30px)scale(0.92)} }
        @keyframes lp-glow   { 0%,100%{box-shadow:0 0 20px rgba(0,219,233,0.3)} 50%{box-shadow:0 0 40px rgba(0,219,233,0.6),0 0 60px rgba(112,0,255,0.3)} }
        .lp-feat:hover { transform:translateY(-4px) !important; box-shadow:0 12px 40px rgba(0,219,233,0.14) !important; }
        .lp-price:hover { transform:scale(1.02) !important; }
        .lp-cta-primary:hover { transform:translateY(-2px) !important; box-shadow:0 8px 30px rgba(0,219,233,0.4),0 4px 20px rgba(112,0,255,0.3) !important; }
        .lp-cta-secondary:hover { background:rgba(255,255,255,0.08) !important; }

        .mira-scene { width:100%; min-height:320px; background:transparent; display:flex; align-items:center; justify-content:center; position:relative; overflow:visible; }
        .mira-glow-ring { position:absolute; width:340px; height:340px; border-radius:50%; background:radial-gradient(circle,rgba(20,100,255,0.10) 0%,transparent 70%); animation:mira-pulse 3s ease-in-out infinite; }
        @keyframes mira-pulse { 0%,100%{opacity:0.5;transform:scale(0.9)} 50%{opacity:1;transform:scale(1.1)} }
        .mira-star { position:absolute; bottom:20px; right:24px; color:#4a80b0; font-size:14px; animation:mira-twinkle 2.5s ease-in-out infinite; }
        @keyframes mira-twinkle { 0%,100%{opacity:0.3} 50%{opacity:1} }
        .mira-logo-group { transform-origin:60px 45px; animation:mira-logoIn 1.2s cubic-bezier(0.22,1,0.36,1) forwards; opacity:0; }
        @keyframes mira-logoIn { 0%{opacity:0;transform:scale(0.4) rotate(-8deg)} 60%{opacity:1;transform:scale(1.08) rotate(2deg)} 100%{opacity:1;transform:scale(1) rotate(0deg)} }
        .mira-face-ll { animation:mira-faceIn 0.6s 0.2s cubic-bezier(0.22,1,0.36,1) both; }
        .mira-face-ld { animation:mira-faceIn 0.6s 0.35s cubic-bezier(0.22,1,0.36,1) both; }
        .mira-face-rd { animation:mira-faceIn 0.6s 0.5s cubic-bezier(0.22,1,0.36,1) both; }
        .mira-face-rl { animation:mira-faceIn 0.6s 0.65s cubic-bezier(0.22,1,0.36,1) both; }
        .mira-face-cp { animation:mira-faceIn 0.5s 0.75s cubic-bezier(0.22,1,0.36,1) both; }
        .mira-face-hl { animation:mira-faceIn 0.4s 0.85s ease both; }
        .mira-face-hr { animation:mira-faceIn 0.4s 0.9s ease both; }
        .mira-face-wave { animation:mira-waveIn 0.6s 1s ease both; }
        .mira-face-sheen { animation:mira-sheenIn 0.5s 1.1s ease both; }
        @keyframes mira-faceIn { from{opacity:0;transform:scale(0.7)} to{opacity:1;transform:scale(1)} }
        @keyframes mira-waveIn { from{opacity:0;stroke-dashoffset:120} to{opacity:1;stroke-dashoffset:0} }
        @keyframes mira-sheenIn { from{opacity:0} to{opacity:0.6} }
        .mira-float-group { animation:mira-float 4s 1.5s ease-in-out infinite; transform-origin:60px 45px; }
        @keyframes mira-float { 0%,100%{transform:translateY(0px)} 50%{transform:translateY(-6px)} }
      `}</style>

      {/* ── NAVBAR ──────────────────────────────────────────────── */}
      <nav
        className="fixed top-0 left-0 right-0 z-50 flex items-center justify-between px-6 py-4"
        style={{ background: "rgba(11,19,38,0.88)", backdropFilter: "blur(20px)", WebkitBackdropFilter: "blur(20px)", borderBottom: "1px solid rgba(255,255,255,0.05)" }}
      >
        <div className="flex items-center">
          <svg viewBox="0 0 120 90" width="44" height="33" xmlns="http://www.w3.org/2000/svg" style={{ overflow: "visible" }}>
            <defs>
              <linearGradient id="navGL" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stopColor="#a8d8ff"/><stop offset="100%" stopColor="#1a6fff"/></linearGradient>
              <linearGradient id="navGD" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stopColor="#60b8ff"/><stop offset="60%" stopColor="#1a8fff"/><stop offset="100%" stopColor="#00d4ff"/></linearGradient>
              <linearGradient id="navGC" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor="#3090ff"/><stop offset="100%" stopColor="#0050d0"/></linearGradient>
              <linearGradient id="navGH" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor="#d0eeff"/><stop offset="100%" stopColor="#70b8ff"/></linearGradient>
              <filter id="navGlow" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
            </defs>
            <g className="mira-float-group" filter="url(#navGlow)">
              <polygon points="10,75 10,18 24,18 24,65" fill="url(#navGL)" opacity="0.88"/>
              <polygon points="10,18 24,18 57,52 50,62" fill="url(#navGD)" opacity="0.92"/>
              <polygon points="110,18 96,18 63,52 70,62" fill="url(#navGD)" opacity="0.92"/>
              <polygon points="110,75 110,18 96,18 96,65" fill="url(#navGL)" opacity="0.88"/>
              <polygon points="50,62 57,52 60,58 63,52 70,62 60,76" fill="url(#navGC)" opacity="0.80"/>
              <polygon points="10,18 17,11 24,18" fill="url(#navGH)" opacity="0.75"/>
              <polygon points="110,18 103,11 96,18" fill="url(#navGH)" opacity="0.75"/>
            </g>
          </svg>
        </div>
        <div className="hidden md:flex items-center gap-6">
          {[["Fonctionnalités", () => document.getElementById("lp-features")?.scrollIntoView({ behavior: "smooth" })],
            ["Tarifs",          () => document.getElementById("lp-pricing")?.scrollIntoView({ behavior: "smooth" })],
            ["Contact",         null]].map(([label, handler]) => (
            <button key={label} onClick={handler} className="text-sm transition-colors"
              style={{ color: "#849495", background: "none", border: "none", cursor: "pointer" }}
              onMouseEnter={e => e.currentTarget.style.color = "#dae2fd"}
              onMouseLeave={e => e.currentTarget.style.color = "#849495"}>
              {label}
            </button>
          ))}
        </div>
        <button onClick={onStart} className="text-sm px-4 py-2 rounded-full font-semibold transition-all"
          style={{ background: "linear-gradient(135deg, #00dbe9, #7000ff)", color: "#fff", border: "none", cursor: "pointer" }}>
          Connexion →
        </button>
      </nav>

      {/* ── HERO ────────────────────────────────────────────────── */}
      <section className="relative min-h-screen flex items-center justify-center overflow-hidden" style={{ paddingTop: "80px" }}>
        <ParticlesCanvas />
        <div className="absolute rounded-full blur-3xl" style={{ width: "500px", height: "500px", background: "radial-gradient(circle,#00f0ff 0%,transparent 70%)", top: "-100px", left: "-100px", opacity: 0.1, animation: "lp-orb1 22s ease-in-out infinite" }} />
        <div className="absolute rounded-full blur-3xl" style={{ width: "400px", height: "400px", background: "radial-gradient(circle,#7000ff 0%,transparent 70%)", bottom: 0, right: "-80px", opacity: 0.1, animation: "lp-orb2 28s ease-in-out infinite" }} />

        <div className="relative z-10 text-center px-6 max-w-3xl mx-auto">
          {/* Hero scene */}
          <div className="mira-scene mb-3">
            <div className="mira-glow-ring" />
            <div className="mira-star">✦</div>
            <svg viewBox="0 0 120 90" width="220" height="165" xmlns="http://www.w3.org/2000/svg" style={{ overflow: "visible" }}>
              <defs>
                <linearGradient id="gLeft" x1="0" y1="0" x2="1" y2="1">
                  <stop offset="0%" stopColor="#a8d8ff"/>
                  <stop offset="100%" stopColor="#1a6fff"/>
                </linearGradient>
                <linearGradient id="gDiag" x1="0" y1="0" x2="1" y2="1">
                  <stop offset="0%" stopColor="#60b8ff"/>
                  <stop offset="60%" stopColor="#1a8fff"/>
                  <stop offset="100%" stopColor="#00d4ff"/>
                </linearGradient>
                <linearGradient id="gCenter" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stopColor="#3090ff"/>
                  <stop offset="100%" stopColor="#0050d0"/>
                </linearGradient>
                <linearGradient id="gHighlight" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stopColor="#d0eeff"/>
                  <stop offset="100%" stopColor="#70b8ff"/>
                </linearGradient>
                <filter id="miraGlow" x="-40%" y="-40%" width="180%" height="180%">
                  <feGaussianBlur stdDeviation="5" result="blur"/>
                  <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
                </filter>
              </defs>
              <g className="mira-float-group">
                <g className="mira-logo-group" filter="url(#miraGlow)">
                  <polygon className="mira-face-ll" points="10,75 10,18 24,18 24,65" fill="url(#gLeft)" opacity="0.88"/>
                  <polygon className="mira-face-ld" points="10,18 24,18 57,52 50,62" fill="url(#gDiag)" opacity="0.92"/>
                  <polygon className="mira-face-rd" points="110,18 96,18 63,52 70,62" fill="url(#gDiag)" opacity="0.92"/>
                  <polygon className="mira-face-rl" points="110,75 110,18 96,18 96,65" fill="url(#gLeft)" opacity="0.88"/>
                  <polygon className="mira-face-cp" points="50,62 57,52 60,58 63,52 70,62 60,76" fill="url(#gCenter)" opacity="0.80"/>
                  <polygon className="mira-face-hl" points="10,18 17,11 24,18" fill="url(#gHighlight)" opacity="0.75"/>
                  <polygon className="mira-face-hr" points="110,18 103,11 96,18" fill="url(#gHighlight)" opacity="0.75"/>
                  <path className="mira-face-wave"
                    d="M24 42 Q40 28 57 42 Q68 52 80 38 Q90 28 96 42"
                    fill="none" stroke="rgba(200,235,255,0.55)" strokeWidth="1.8"
                    strokeLinecap="round" strokeDasharray="120" strokeDashoffset="0"/>
                  <line className="mira-face-sheen" x1="10" y1="18" x2="24" y2="18" stroke="rgba(220,245,255,0.7)" strokeWidth="1"/>
                  <line className="mira-face-sheen" x1="96" y1="18" x2="110" y2="18" stroke="rgba(220,245,255,0.7)" strokeWidth="1"/>
                </g>
              </g>
            </svg>
          </div>

          {/* Title */}
          <h1 className="font-extrabold leading-tight mb-6" style={{ fontSize: "clamp(2.4rem, 7vw, 5rem)", letterSpacing: "-0.02em" }}>
            <span style={{ color: "#ffffff" }}>Ton Marketing IA</span>
            <br />
            <span style={{ background: "linear-gradient(90deg, #00dbe9, #7000ff)", WebkitBackgroundClip: "text", WebkitTextFillColor: "transparent", backgroundClip: "text", minHeight: "1.2em", display: "inline-block" }}>
              {heroPhrase || " "}
              <span style={{ animation: "lp-blink 0.8s step-end infinite", WebkitTextFillColor: "#00dbe9", color: "#00dbe9" }}>|</span>
            </span>
          </h1>

          {/* Subtitle */}
          <p className="text-lg md:text-xl mb-10 max-w-xl mx-auto leading-relaxed" style={{ color: "#849495" }}>
            Génère une stratégie marketing complète adaptée au marché algérien.
            <br />
            <span style={{ color: "#c8d4e0" }}>Localisée. Intelligente. Accessible.</span>
          </p>

          {/* CTAs */}
          <div className="flex flex-col sm:flex-row gap-4 justify-center mb-12">
            <button onClick={onStart} className="lp-cta-primary px-8 py-4 rounded-full font-bold text-base transition-all duration-200"
              style={{ background: "linear-gradient(135deg, #00dbe9, #7000ff)", color: "#fff", border: "none", cursor: "pointer", letterSpacing: "0.02em" }}>
              Commencer gratuitement →
            </button>
            <button onClick={scrollToDemo} className="lp-cta-secondary px-8 py-4 rounded-full font-semibold text-base transition-all duration-200"
              style={{ background: "rgba(255,255,255,0.04)", border: "1px solid rgba(255,255,255,0.12)", color: "#c8d4e0", cursor: "pointer" }}>
              Voir la démo ↓
            </button>
          </div>

          {/* Social proof */}
          <div className="flex flex-wrap justify-center items-center gap-2 text-sm" style={{ color: "#546668" }}>
            <span>Testé sur 15+ secteurs algériens :</span>
            {["🍽️", "👗", "💇", "🏋️", "☕", "🏪"].map((icon, i) => (
              <span key={i} className="text-xl">{icon}</span>
            ))}
          </div>
        </div>

        {/* Scroll hint */}
        <div className="absolute bottom-8 left-1/2 -translate-x-1/2 flex flex-col items-center gap-1" style={{ opacity: 0.4 }}>
          <div style={{ width: "1px", height: "36px", background: "linear-gradient(to bottom, transparent, #00dbe9)" }} />
        </div>
      </section>

      {/* ── PROBLÈME / SOLUTION ─────────────────────────────────── */}
      <section className="py-24 px-6">
        <div className="max-w-5xl mx-auto grid md:grid-cols-2 gap-8">
          <FadeIn from="left">
            <div className="p-6 rounded-2xl h-full" style={{ background: "rgba(255,60,60,0.04)", border: "1px solid rgba(255,60,60,0.12)" }}>
              <h2 className="text-2xl font-extrabold mb-6" style={{ color: "#ff6b6b" }}>Le problème</h2>
              <div className="space-y-4">
                {[
                  "Les agences coûtent 30 000 à 150 000 DZD par campagne",
                  "Les outils IA étrangers ignorent le contexte algérien",
                  "Pas de support du registre local algérien",
                ].map((txt, i) => (
                  <FadeIn key={i} delay={i * 100} from="left">
                    <div className="flex gap-3 p-4 rounded-xl" style={{ background: "rgba(255,60,60,0.06)", border: "1px solid rgba(255,60,60,0.1)" }}>
                      <span className="shrink-0 text-lg">❌</span>
                      <p className="text-sm leading-relaxed" style={{ color: "#c8d4e0" }}>{txt}</p>
                    </div>
                  </FadeIn>
                ))}
              </div>
            </div>
          </FadeIn>

          <FadeIn from="right">
            <div className="p-6 rounded-2xl h-full" style={{ background: "rgba(0,219,233,0.04)", border: "1px solid rgba(0,219,233,0.12)" }}>
              <h2 className="text-2xl font-extrabold mb-6" style={{ color: "#00dbe9" }}>Notre solution</h2>
              <div className="space-y-4">
                {[
                  "50× moins cher qu'une agence traditionnelle",
                  "2 789 données algériennes réelles intégrées",
                  "Contenu adapté au marché local et à sa culture",
                ].map((txt, i) => (
                  <FadeIn key={i} delay={i * 100} from="right">
                    <div className="flex gap-3 p-4 rounded-xl" style={{ background: "rgba(0,219,233,0.06)", border: "1px solid rgba(0,219,233,0.1)" }}>
                      <span className="shrink-0 text-lg">✅</span>
                      <p className="text-sm leading-relaxed" style={{ color: "#c8d4e0" }}>{txt}</p>
                    </div>
                  </FadeIn>
                ))}
              </div>
            </div>
          </FadeIn>
        </div>
      </section>

      {/* ── COMMENT ÇA MARCHE ───────────────────────────────────── */}
      <section id="lp-how" className="py-24 px-6">
        <FadeIn>
          <h2 className="text-3xl md:text-4xl font-extrabold text-center mb-3" style={{ color: "#dae2fd", letterSpacing: "-0.02em" }}>
            3 étapes. Quelques minutes. Une campagne complète.
          </h2>
        </FadeIn>
        <div className="max-w-4xl mx-auto mt-16">
          <div className="flex flex-col md:flex-row items-start md:items-center justify-between gap-10 relative">
            {/* connecting line desktop */}
            <div className="hidden md:block absolute top-10 left-[16%] right-[16%] h-px" style={{ background: "linear-gradient(90deg, #00dbe9, #7000ff)", opacity: 0.4 }} />

            {[
              { icon: "📝", num: "01", title: "Décris ton business",
                desc: "12 champs simples et intuitifs. Ton secteur, ta ville, ton budget, ton objectif." },
              { icon: "⚡", num: "02", title: "L'IA analyse",
                desc: "Notre IA analyse le marché algérien et génère une stratégie personnalisée.", pulse: true },
              { icon: "🚀", num: "03", title: "Campagne prête",
                desc: "Stratégie complète, planning éditorial, contenu adapté, horaires optimaux. Export PDF inclus." },
            ].map((item, i) => (
              <FadeIn key={i} delay={i * 150} className="flex-1 text-center">
                <div className="relative">
                  <div
                    className="w-20 h-20 rounded-2xl flex items-center justify-center text-3xl mx-auto mb-4"
                    style={{
                      background: "rgba(255,255,255,0.04)",
                      border: "1px solid rgba(255,255,255,0.1)",
                      ...(item.pulse ? { animation: "lp-glow 2s infinite" } : {}),
                    }}
                  >
                    {item.icon}
                    {item.pulse && (
                      <div className="absolute -top-2 -right-2 text-xs px-2 py-0.5 rounded-full font-bold"
                        style={{ background: "linear-gradient(135deg, #00dbe9, #7000ff)", color: "#fff", animation: "lp-pulse 1.5s infinite" }}>
                        En cours…
                      </div>
                    )}
                  </div>
                  <div className="text-xs font-mono mb-2" style={{ color: "#00dbe9", letterSpacing: "0.12em" }}>ÉTAPE {item.num}</div>
                  <h3 className="text-lg font-bold text-white mb-2">{item.title}</h3>
                  <p className="text-sm leading-relaxed" style={{ color: "#849495" }}>{item.desc}</p>
                </div>
              </FadeIn>
            ))}
          </div>
        </div>
      </section>

      {/* ── FEATURES ────────────────────────────────────────────── */}
      <section id="lp-features" className="py-24 px-6">
        <FadeIn>
          <h2 className="text-3xl md:text-4xl font-extrabold text-center mb-3" style={{ color: "#dae2fd", letterSpacing: "-0.02em" }}>
            Tout ce dont tu as besoin
          </h2>
          <p className="text-center mb-14" style={{ color: "#849495" }}>
            Une suite complète d'outils marketing IA pensés pour l'Algérie
          </p>
        </FadeIn>
        <div className="max-w-5xl mx-auto grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5">
          {[
            { icon: "🔍", title: "Researcher IA",         desc: "Analyse le marché algérien avant de générer ta stratégie" },
            { icon: "📊", title: "Stratégie complète",    desc: "Positionnement, budget, canaux, angle marketing" },
            { icon: "✍️", title: "Contenu localisé",     desc: "Posts, scripts TikTok, messages WhatsApp adaptés" },
            { icon: "📱", title: "Sélection canaux",      desc: "Facebook, Instagram, TikTok, WhatsApp — les bons pour toi" },
            { icon: "📅", title: "Planning éditorial",    desc: "Calendrier hebdomadaire prêt à suivre" },
            { icon: "⏰", title: "Horaires optimaux",     desc: "Publication aux heures de pointe algériennes" },
            { icon: "💬", title: "Chatbot Dali",          desc: "Assistant marketing IA disponible 24h/24" },
            { icon: "📄", title: "Export PDF",            desc: "Ta campagne téléchargeable en un clic" },
            { icon: "📚", title: "Historique",            desc: "Toutes tes campagnes sauvegardées" },
          ].map((f, i) => (
            <FadeIn key={i} delay={(i % 3) * 80}>
              <div
                className="lp-feat p-5 rounded-2xl transition-all duration-300 cursor-default h-full"
                style={{ background: "rgba(255,255,255,0.03)", border: "1px solid rgba(255,255,255,0.07)" }}
              >
                <div className="text-3xl mb-3">{f.icon}</div>
                <h3 className="font-bold text-white mb-1.5">{f.title}</h3>
                <p className="text-sm leading-relaxed" style={{ color: "#849495" }}>{f.desc}</p>
              </div>
            </FadeIn>
          ))}
        </div>
      </section>

      {/* ── CHATBOT PREVIEW ─────────────────────────────────────── */}
      <section className="py-24 px-6">
        <FadeIn>
          <h2 className="text-3xl md:text-4xl font-extrabold text-center mb-3" style={{ color: "#dae2fd", letterSpacing: "-0.02em" }}>
            Dali — Ton assistant marketing IA
          </h2>
          <p className="text-center mb-12" style={{ color: "#849495" }}>
            Pose-lui n'importe quelle question sur ta stratégie
          </p>
        </FadeIn>
        <FadeIn>
          <ChatPreview />
        </FadeIn>
      </section>

      {/* ── PRICING ─────────────────────────────────────────────── */}
      <section id="lp-pricing" className="py-24 px-6">
        <FadeIn>
          <h2 className="text-3xl md:text-4xl font-extrabold text-center mb-3" style={{ color: "#dae2fd", letterSpacing: "-0.02em" }}>
            Simple. Transparent. Accessible.
          </h2>
          <p className="text-center mb-16" style={{ color: "#849495" }}>Aucune surprise. Résiliable à tout moment.</p>
        </FadeIn>
        <div className="max-w-4xl mx-auto grid grid-cols-1 md:grid-cols-3 gap-6 items-stretch">
          {[
            { name: "STARTER",  price: "2 900", features: ["5 campagnes/mois", "Export PDF", "Historique 30 jours"], highlight: false },
            { name: "PRO",      price: "5 900", features: ["20 campagnes/mois", "Historique illimité", "Chatbot Dali", "Support prioritaire"], highlight: true },
            { name: "BUSINESS", price: "9 900", features: ["Campagnes illimitées", "Support prioritaire", "Accès API", "Onboarding dédié"], highlight: false },
          ].map((plan, i) => (
            <FadeIn key={i} delay={i * 100}>
              <div
                className="lp-price relative p-6 rounded-2xl flex flex-col h-full transition-all duration-300"
                style={{
                  background:  plan.highlight ? "rgba(0,219,233,0.06)" : "rgba(255,255,255,0.03)",
                  border:      plan.highlight ? "1px solid rgba(0,219,233,0.3)" : "1px solid rgba(255,255,255,0.07)",
                  boxShadow:   plan.highlight ? "0 0 40px rgba(0,219,233,0.1),0 0 80px rgba(112,0,255,0.06)" : "none",
                }}
              >
                {plan.highlight && (
                  <div className="absolute -top-3 left-1/2 -translate-x-1/2 px-4 py-1 rounded-full text-xs font-bold"
                    style={{ background: "linear-gradient(135deg, #00dbe9, #7000ff)", color: "#fff" }}>
                    ⭐ Recommandé
                  </div>
                )}
                <div className="mb-5">
                  <div className="text-xs tracking-widest font-semibold mb-2" style={{ color: plan.highlight ? "#00dbe9" : "#849495", fontFamily: "'Space Grotesk', monospace" }}>{plan.name}</div>
                  <div className="flex items-baseline gap-1">
                    <span className="text-4xl font-extrabold" style={{ color: plan.highlight ? "#dae2fd" : "#c8d4e0" }}>{plan.price}</span>
                    <span className="text-sm" style={{ color: "#849495" }}>DZD/mois</span>
                  </div>
                </div>
                <ul className="space-y-3 flex-1 mb-6">
                  {plan.features.map((f, j) => (
                    <li key={j} className="flex items-center gap-2 text-sm" style={{ color: "#c8d4e0" }}>
                      <span style={{ color: "#00dbe9" }}>✓</span> {f}
                    </li>
                  ))}
                </ul>
                <button
                  onClick={onStart}
                  className="w-full py-3 rounded-full font-bold text-sm transition-all duration-200 mt-auto"
                  style={plan.highlight
                    ? { background: "linear-gradient(135deg, #00dbe9, #7000ff)", color: "#fff", border: "none", cursor: "pointer" }
                    : { background: "rgba(255,255,255,0.05)", border: "1px solid rgba(255,255,255,0.12)", color: "#c8d4e0", cursor: "pointer" }}
                >
                  Commencer →
                </button>
              </div>
            </FadeIn>
          ))}
        </div>
        <FadeIn>
          <p className="text-center mt-8 text-sm" style={{ color: "#546668" }}>
            ✅ Première campagne gratuite &nbsp;&nbsp; ✅ Sans engagement
          </p>
        </FadeIn>
      </section>

      {/* ── TESTIMONIALS ────────────────────────────────────────── */}
      <section className="py-24 px-6">
        <FadeIn>
          <h2 className="text-3xl md:text-4xl font-extrabold text-center mb-12" style={{ color: "#dae2fd", letterSpacing: "-0.02em" }}>
            Ce que disent nos utilisateurs
          </h2>
        </FadeIn>
        <FadeIn>
          <TestimonialsCarousel />
        </FadeIn>
      </section>

      {/* ── FINAL CTA ───────────────────────────────────────────── */}
      <section className="py-32 px-6 relative overflow-hidden">
        <div className="absolute rounded-full blur-3xl" style={{ width: "700px", height: "700px", background: "radial-gradient(circle,#00f0ff 0%,transparent 70%)", top: "-250px", left: "50%", transform: "translateX(-50%)", opacity: 0.07, animation: "lp-orb1 22s ease-in-out infinite" }} />
        <FadeIn>
          <div className="text-center relative z-10 max-w-2xl mx-auto">
            <h2 className="text-4xl md:text-5xl font-extrabold mb-4" style={{ color: "#dae2fd", letterSpacing: "-0.02em" }}>
              Prêt à transformer ton marketing ?
            </h2>
            <p className="text-lg mb-10" style={{ color: "#849495" }}>
              Rejoins les PME algériennes qui ont choisi l'IA locale.
            </p>
            <button
              onClick={onStart}
              className="lp-cta-primary px-10 py-5 rounded-full font-bold text-lg transition-all duration-200"
              style={{ background: "linear-gradient(135deg, #00dbe9, #7000ff)", color: "#fff", border: "none", cursor: "pointer", letterSpacing: "0.02em" }}
            >
              Commencer gratuitement →
            </button>
            <p className="mt-6 text-sm" style={{ color: "#546668" }}>
              ✅ Pas de carte bancaire &nbsp;&nbsp; ✅ Première campagne gratuite
            </p>
          </div>
        </FadeIn>
      </section>

      {/* ── FOOTER ──────────────────────────────────────────────── */}
      <footer className="px-6 py-12" style={{ borderTop: "1px solid rgba(255,255,255,0.05)" }}>
        <div className="max-w-5xl mx-auto">
          <div className="flex flex-col md:flex-row items-center justify-between gap-6">
            <div className="flex items-center">
              <svg viewBox="0 0 120 90" width="44" height="33" xmlns="http://www.w3.org/2000/svg" style={{ overflow: "visible" }}>
                <defs>
                  <linearGradient id="ftGL" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stopColor="#a8d8ff"/><stop offset="100%" stopColor="#1a6fff"/></linearGradient>
                  <linearGradient id="ftGD" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stopColor="#60b8ff"/><stop offset="60%" stopColor="#1a8fff"/><stop offset="100%" stopColor="#00d4ff"/></linearGradient>
                  <linearGradient id="ftGC" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor="#3090ff"/><stop offset="100%" stopColor="#0050d0"/></linearGradient>
                  <linearGradient id="ftGH" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor="#d0eeff"/><stop offset="100%" stopColor="#70b8ff"/></linearGradient>
                  <filter id="ftGlow" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
                </defs>
                <g className="mira-float-group" filter="url(#ftGlow)">
                  <polygon points="10,75 10,18 24,18 24,65" fill="url(#ftGL)" opacity="0.88"/>
                  <polygon points="10,18 24,18 57,52 50,62" fill="url(#ftGD)" opacity="0.92"/>
                  <polygon points="110,18 96,18 63,52 70,62" fill="url(#ftGD)" opacity="0.92"/>
                  <polygon points="110,75 110,18 96,18 96,65" fill="url(#ftGL)" opacity="0.88"/>
                  <polygon points="50,62 57,52 60,58 63,52 70,62 60,76" fill="url(#ftGC)" opacity="0.80"/>
                  <polygon points="10,18 17,11 24,18" fill="url(#ftGH)" opacity="0.75"/>
                  <polygon points="110,18 103,11 96,18" fill="url(#ftGH)" opacity="0.75"/>
                </g>
              </svg>
            </div>
            <div className="flex gap-6">
              {["Accueil", "Fonctionnalités", "Tarifs", "Contact"].map(l => (
                <button key={l} className="text-sm transition-colors"
                  style={{ color: "#546668", background: "none", border: "none", cursor: "pointer" }}
                  onMouseEnter={e => e.currentTarget.style.color = "#849495"}
                  onMouseLeave={e => e.currentTarget.style.color = "#546668"}>
                  {l}
                </button>
              ))}
            </div>
            <div className="text-sm" style={{ color: "#546668" }}>Fait avec ❤️ à Oran, Algérie 🇩🇿</div>
          </div>
          <div className="text-center mt-8 text-xs" style={{ color: "#3b494b" }}>
            © 2026 MIRA. Tous droits réservés.
          </div>
        </div>
      </footer>
    </div>
  )
}
