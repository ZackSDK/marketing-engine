import { useState } from "react"
import ChatBot from "./ChatBot"

/* ══ Helpers ══ */
const isObject = (v) => v && typeof v === "object" && !Array.isArray(v)

const isStringable = (val) => {
  if (!val && val !== 0) return false
  return typeof val === "string" || typeof val === "number" || typeof val === "boolean"
}

/* ── Animated mesh background ── */
function MeshBackground() {
  return (
    <div className="fixed inset-0 -z-10 overflow-hidden bg-[#0b1326]">
      <div className="absolute rounded-full blur-[100px] opacity-30" style={{ width:"600px",height:"600px",background:"radial-gradient(circle,#00f0ff 0%,transparent 70%)",top:"-100px",left:"-100px",animation:"orbFloat1 20s ease-in-out infinite" }} />
      <div className="absolute rounded-full blur-[100px] opacity-20" style={{ width:"500px",height:"500px",background:"radial-gradient(circle,#7000ff 0%,transparent 70%)",bottom:"10%",right:"-80px",animation:"orbFloat2 25s ease-in-out infinite" }} />
      <div className="absolute rounded-full blur-[80px] opacity-15" style={{ width:"400px",height:"400px",background:"radial-gradient(circle,#f4ccff 0%,transparent 70%)",top:"40%",left:"40%",animation:"orbFloat3 18s ease-in-out infinite" }} />
      <style>{`
        @keyframes orbFloat1{0%,100%{transform:translate(0,0) scale(1)}33%{transform:translate(60px,40px) scale(1.05)}66%{transform:translate(-30px,80px) scale(0.95)}}
        @keyframes orbFloat2{0%,100%{transform:translate(0,0) scale(1)}40%{transform:translate(-80px,-50px) scale(1.08)}70%{transform:translate(40px,30px) scale(0.92)}}
        @keyframes orbFloat3{0%,100%{transform:translate(0,0) scale(1)}50%{transform:translate(-60px,60px) scale(1.1)}}
      `}</style>
    </div>
  )
}

/* ── UI Components ── */
function GlassCard({ children, className = "", glow = false, noPadding = false }) {
  return (
    <div className={`rounded-2xl ${noPadding ? "" : "p-6"} ${className}`} style={{
      background:"rgba(255,255,255,0.03)",
      backdropFilter:"blur(20px)",WebkitBackdropFilter:"blur(20px)",
      border:"1px solid rgba(255,255,255,0.05)",
      boxShadow:glow
        ?"0 0 30px rgba(0,240,255,0.05), inset 0 1px 0 rgba(255,255,255,0.1)"
        :"inset 0 1px 0 rgba(255,255,255,0.05)",
      overflow: "hidden"
    }}>
      {children}
    </div>
  )
}

function SectionDivider({ label }) {
  return (
    <div className="flex items-center gap-4 mt-12 mb-6">
      <div className="h-px flex-1 bg-white/5" />
      <span className="text-sm font-bold uppercase tracking-[0.2em] text-[#00dbe9]">{label}</span>
      <div className="h-px flex-1 bg-white/5" />
    </div>
  )
}

function CardLabel({ children }) {
  return <h3 className="text-xs mb-3 font-semibold uppercase tracking-widest text-[#849495] flex items-center gap-2">
    <span className="w-1.5 h-1.5 rounded-full bg-[#00dbe9]" />
    {children}
  </h3>
}

function Pill({ children, accent=false }) {
  if (!isStringable(children)) return null
  return (
    <span className="inline-flex items-center px-3 py-1 rounded-full text-xs font-semibold whitespace-nowrap" style={{
      background:accent?"rgba(0,240,255,0.1)":"rgba(255,255,255,0.03)",
      border:accent?"1px solid rgba(0,240,255,0.2)":"1px solid rgba(255,255,255,0.08)",
      color:accent?"#00f0ff":"#b9cacb",
    }}>{String(children)}</span>
  )
}

/* ── Smart recursive renderer ── */
function SmartValue({ value, color="#dae2fd", level=0 }) {
  if (value === null || value === undefined || value === "") return <span className="text-white/30 italic text-sm">Non renseigné</span>

  if (isStringable(value)) {
    return <span className="whitespace-pre-wrap break-words leading-relaxed text-sm" style={{ color }}>{String(value)}</span>
  }

  if (Array.isArray(value)) {
    if (value.length === 0) return <span className="text-white/30 italic text-sm">Vide</span>
    return (
      <ul className="flex flex-col gap-2 w-full">
        {value.map((item,i) => (
          <li key={i} className="flex gap-3 items-start bg-white/5 p-3 rounded-xl border border-white/5">
            <span className="shrink-0 w-6 h-6 rounded-full flex items-center justify-center text-xs font-bold bg-[#00dbe9]/10 text-[#00dbe9] border border-[#00dbe9]/20">
              {i+1}
            </span>
            <div className="pt-0.5 flex-1 break-words"><SmartValue value={item} color={color} level={level+1} /></div>
          </li>
        ))}
      </ul>
    )
  }

  if (isObject(value)) {
    const keys = Object.keys(value)
    if (keys.length === 0) return <span className="text-white/30 italic text-sm">Vide</span>
    
    return (
      <div className="flex flex-col gap-3 w-full">
        {keys.map((k) => {
          const v = value[k]
          const label = k.replace(/_/g," ")
          return (
            <div key={k} className="flex flex-col gap-1.5 w-full">
              <span className="text-xs font-semibold uppercase tracking-wider text-[#849495]">{label}</span>
              <div className="w-full">
                {isObject(v) || Array.isArray(v) ? (
                  <div className="pl-3 border-l-2 border-white/10 my-1">
                    <SmartValue value={v} color={color} level={level+1} />
                  </div>
                ) : (
                  <SmartValue value={v} color={color} level={level+1} />
                )}
              </div>
            </div>
          )
        })}
      </div>
    )
  }

  return null
}

function Collapsible({ title, defaultOpen=false, children }) {
  const [open, setOpen] = useState(defaultOpen)
  return (
    <GlassCard noPadding className="transition-all duration-300">
      <button 
        onClick={()=>setOpen(!open)} 
        className="w-full flex items-center justify-between p-5 text-left bg-transparent border-none cursor-pointer hover:bg-white/5 transition-colors"
      >
        <span className="text-sm font-bold uppercase tracking-widest text-white">{title}</span>
        <span className={`text-[#00dbe9] transition-transform duration-300 ${open ? "rotate-180" : ""}`}>
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><polyline points="6 9 12 15 18 9"></polyline></svg>
        </span>
      </button>
      <div className={`overflow-hidden transition-all duration-300 ease-in-out ${open ? "max-h-[5000px] opacity-100" : "max-h-0 opacity-0"}`}>
        <div className="p-5 pt-0 border-t border-white/5">
          {children}
        </div>
      </div>
    </GlassCard>
  )
}

/* ══════════════════════════════════════════
   MAIN
══════════════════════════════════════════ */
export default function StrategyResult({ results, brief = {}, onReset, hideNewBriefButton = false }) {
  const [exporting, setExporting] = useState(false)

  const isOldRecord = results && !results.strategy && results.positionnement
  const strategy = isOldRecord ? results : (results?.strategy || {})
  const channels = results?.channels || {}
  const content_plan = results?.content_plan || {}
  const schedule = results?.schedule || {}
  const content = results?.content || {}
  const research = results?.research || {}
  const nom_business = results?.nom_business || ""

  const handleExportPDF = async () => {
    setExporting(true)
    try {
      const { jsPDF } = await import("jspdf")
      const doc = new jsPDF({ unit: "mm", format: "a4", orientation: "portrait" })

      const pageW = doc.internal.pageSize.getWidth()
      const pageH = doc.internal.pageSize.getHeight()
      const margin = 15
      const cW = pageW - 2 * margin
      let y = margin

      const checkBreak = (needed = 12) => { if (y + needed > pageH - 16) { doc.addPage(); y = margin + 4 } }

      const setStyle = (size, style, r, g, b) => {
        doc.setFont("helvetica", style)
        doc.setFontSize(size)
        doc.setTextColor(r, g, b)
      }

      const writeText = (text, x = margin, lineH = 5) => {
        const lines = doc.splitTextToSize(String(text).replace(/[^\x00-\x7FÀ-öø-ÿ]/g, ""), cW - (x - margin))
        checkBreak(lines.length * lineH + 2)
        doc.text(lines, x, y)
        y += lines.length * lineH + 1
      }

      const toStr = (value) => {
        if (!value && value !== 0) return ""
        if (typeof value === "string" || typeof value === "number") return String(value)
        if (Array.isArray(value)) return value.map((v, i) => `${i + 1}. ${typeof v === "object" ? Object.entries(v).map(([k, val]) => `${k.replace(/_/g, " ")}: ${val}`).join(", ") : v}`).join("\n")
        if (typeof value === "object") return Object.entries(value).map(([k, v]) => `${k.replace(/_/g, " ")}: ${typeof v === "object" ? JSON.stringify(v) : v}`).join("\n")
        return String(value)
      }

      const addField = (label, value) => {
        const str = toStr(value)
        if (!str.trim()) return
        checkBreak(16)
        setStyle(8, "bold", 132, 148, 149)
        doc.text(label.toUpperCase(), margin, y); y += 4
        setStyle(10, "normal", 45, 55, 72)
        writeText(str, margin, 4.5)
        y += 2
      }

      const addSection = (title) => {
        checkBreak(16)
        doc.setFillColor(245, 245, 255)
        doc.rect(margin, y - 3, cW, 9, "F")
        doc.setFillColor(0, 219, 233)
        doc.rect(margin, y - 3, 3, 9, "F")
        setStyle(10, "bold", 112, 0, 255)
        doc.text(title.toUpperCase(), margin + 6, y + 4)
        y += 11
      }

      // ── Header ──
      doc.setFillColor(0, 219, 233); doc.rect(0, 0, pageW / 2, 2, "F")
      doc.setFillColor(112, 0, 255); doc.rect(pageW / 2, 0, pageW / 2, 2, "F")
      y = 10
      setStyle(8, "normal", 0, 219, 233); doc.text("MARKETING ENGINE DZ", margin, y); y += 6
      setStyle(20, "bold", 11, 19, 38); doc.text("Strategie Marketing Complete", margin, y); y += 8
      if (nom_business) { setStyle(14, "bold", 112, 0, 255); doc.text(nom_business, margin, y); y += 7 }
      setStyle(9, "normal", 132, 148, 149)
      const info = [new Date().toLocaleDateString("fr-FR", { day: "numeric", month: "long", year: "numeric" }), results?.ville, results?.secteur].filter(Boolean)
      info.forEach(t => { doc.text(String(t), pageW - margin, y, { align: "right" }); y += 4 })
      y += 3
      doc.setDrawColor(220, 220, 220); doc.line(margin, y, pageW - margin, y); y += 8

      // ── Stratégie ──
      addSection("Stratégie")
      addField("Positionnement", strategy.positionnement)
      addField("Cible détaillée", strategy.cible_detaillee)
      addField("Angle marketing", strategy.angle_marketing)
      addField("Ton", strategy.ton)
      addField("Timing", strategy.timing)
      addField("Idées de contenu", strategy.idees_contenu)
      if (strategy.budget_repartition) addField("Répartition du budget", strategy.budget_repartition)
      y += 3

      // ── Canaux ──
      if (channels.canaux_principaux || strategy.canaux) {
        addSection("Canaux de Distribution")
        addField("Canaux principaux", channels.canaux_principaux || strategy.canaux)
        if (channels.canaux_secondaires) addField("Canaux secondaires", channels.canaux_secondaires)
        if (channels.budget_par_canal) addField("Budget par canal", channels.budget_par_canal)
        if (channels.conseil) addField("Conseil", channels.conseil)
        y += 3
      }

      // ── Plan de contenu ──
      if (content_plan.themes_contenu || content_plan.plan_hebdomadaire || content_plan.formats_recommandes) {
        addSection("Plan de Contenu")
        if (content_plan.themes_contenu) addField("Thèmes", content_plan.themes_contenu)
        if (content_plan.formats_recommandes) addField("Formats recommandés", content_plan.formats_recommandes)
        if (content_plan.plan_hebdomadaire) addField("Plan hebdomadaire", content_plan.plan_hebdomadaire)
        y += 3
      }

      // ── Horaires ──
      if (schedule.horaires_optimaux) {
        addSection("Calendrier & Horaires")
        addField("Horaires optimaux", schedule.horaires_optimaux)
        if (schedule.jours_optimaux) addField("Jours optimaux", schedule.jours_optimaux)
        if (schedule.conseils_timing) addField("Conseils timing", schedule.conseils_timing)
        y += 3
      }

      // ── Exemples ──
      if (content && Object.keys(content).length > 0) {
        addSection("Exemples Prêts à Poster")
        if (content.facebook_post?.texte) addField("Post Facebook / Instagram", content.facebook_post.texte)
        if (content.facebook_post?.hashtags) addField("Hashtags", content.facebook_post.hashtags.join("  "))
        if (content.tiktok_script?.hook) addField("TikTok — Hook", content.tiktok_script.hook)
        if (content.tiktok_script?.contenu) addField("TikTok — Contenu", content.tiktok_script.contenu)
        if (content.tiktok_script?.cta) addField("TikTok — CTA", content.tiktok_script.cta)
        if (content.whatsapp_message?.texte) addField("WhatsApp", content.whatsapp_message.texte)
        y += 3
      }

      // ── Analyse marché ──
      if (research.analyse_marche) {
        addSection("Analyse de Marché")
        if (research.analyse_marche.opportunites) addField("Opportunités", research.analyse_marche.opportunites)
        if (research.analyse_marche.defis) addField("Défis", research.analyse_marche.defis)
        if (research.recommandations_strategiques) addField("Recommandations", research.recommandations_strategiques)
      }

      // ── Footer on every page ──
      const pageCount = doc.getNumberOfPages()
      for (let i = 1; i <= pageCount; i++) {
        doc.setPage(i)
        doc.setDrawColor(220, 220, 220); doc.line(margin, pageH - 12, pageW - margin, pageH - 12)
        setStyle(7, "normal", 170, 170, 170)
        doc.text("Marketing Engine DZ — Mistral · LangGraph · Qdrant", margin, pageH - 7)
        doc.text(`${i} / ${pageCount}`, pageW - margin, pageH - 7, { align: "right" })
        if (i > 1) {
          doc.setFillColor(0, 219, 233); doc.rect(0, 0, pageW / 2, 1.5, "F")
          doc.setFillColor(112, 0, 255); doc.rect(pageW / 2, 0, pageW / 2, 1.5, "F")
        }
      }

      const safeName = nom_business.replace(/[^a-z0-9]/gi, "_").toLowerCase() || "strategie"
      const date = new Date().toLocaleDateString("fr-FR").replace(/\//g, "-")
      doc.save(`strategie_${safeName}_${date}.pdf`)
    } catch (err) {
      console.error("PDF export error:", err)
    } finally {
      setExporting(false)
    }
  }

  return (
    <>
    <div className="min-h-screen font-sans text-white pb-20">
      <MeshBackground />
      
      <div className="max-w-4xl mx-auto pt-10 px-4 sm:px-6 relative z-10">
        
        {/* Header */}
        <div className="flex flex-col md:flex-row md:items-end justify-between gap-6 mb-16">
          <div>
            <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-white/5 border border-white/10 mb-4">
              <div className="w-2 h-2 rounded-full bg-[#00f0ff] animate-pulse" />
              <span className="text-xs font-semibold uppercase tracking-widest text-[#00f0ff]">Stratégie générée</span>
            </div>
            <h1 className="text-4xl sm:text-5xl font-extrabold tracking-tight leading-tight">
              Ton Plan <br className="hidden sm:block"/>
              <span className="text-transparent bg-clip-text bg-gradient-to-r from-[#00f0ff] to-[#d1bcff]">Marketing Complet</span>
            </h1>
          </div>
          
          <div className="flex flex-wrap gap-3 items-center">
            <button
              onClick={handleExportPDF}
              disabled={exporting}
              className="flex items-center gap-2 px-5 py-2.5 rounded-full text-sm font-semibold transition-all hover:scale-105 disabled:opacity-50 disabled:cursor-not-allowed"
              style={{ background: "linear-gradient(135deg, #00dbe9, #7000ff)", color: "#fff" }}
            >
              {exporting ? (
                <>
                  <svg className="animate-spin" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><circle cx="12" cy="12" r="10" strokeOpacity=".25"/><path d="M12 2a10 10 0 0 1 10 10" strokeLinecap="round"/></svg>
                  Export...
                </>
              ) : (
                <>↓ Exporter PDF</>
              )}
            </button>
            <button
              onClick={onReset}
              className="flex items-center gap-2 px-5 py-2.5 rounded-full text-sm font-semibold transition-all hover:bg-white/10 hover:text-white group border border-white/10 bg-white/5 text-[#b9cacb]"
            >
              <span className="group-hover:-translate-x-1 transition-transform">←</span>
              {hideNewBriefButton ? "Retour" : "Nouveau brief"}
            </button>
          </div>
        </div>

        {/* ══ 1. VUE D'ENSEMBLE ══ */}
        <SectionDivider label="Vue d'ensemble" />
        <div className="flex flex-col gap-4">
          <GlassCard glow>
            <div className="flex flex-col sm:flex-row sm:items-start gap-6">
              <div className="sm:w-1/4 pt-1">
                <CardLabel>Positionnement</CardLabel>
              </div>
              <div className="sm:w-3/4 text-lg font-bold text-white leading-relaxed">
                <SmartValue value={strategy.positionnement} color="#fff" />
              </div>
            </div>
          </GlassCard>

          <GlassCard>
            <div className="flex flex-col sm:flex-row sm:items-start gap-6">
              <div className="sm:w-1/4 pt-1">
                <CardLabel>Cible Détaillée</CardLabel>
              </div>
              <div className="sm:w-3/4">
                <div className="bg-white/5 p-5 rounded-xl border border-white/5 shadow-inner">
                  <SmartValue value={strategy.cible_detaillee} />
                </div>
              </div>
            </div>
          </GlassCard>

          <GlassCard>
            <div className="flex flex-col sm:flex-row sm:items-start gap-6">
              <div className="sm:w-1/4 pt-1">
                <CardLabel>Angle Marketing</CardLabel>
              </div>
              <div className="sm:w-3/4">
                <div className="bg-[#7000ff]/10 p-5 rounded-xl border border-[#7000ff]/20 shadow-inner">
                  <div className="text-base text-white leading-relaxed font-medium">
                    <SmartValue value={strategy.angle_marketing} color="#fff" />
                  </div>
                </div>
              </div>
            </div>
          </GlassCard>

          {strategy.budget_repartition && Object.keys(strategy.budget_repartition).length > 0 && (
            <GlassCard>
              <CardLabel>Répartition du Budget</CardLabel>
              <div className="flex flex-col gap-3 mt-4">
                {Object.entries(strategy.budget_repartition).map(([k,v]) => (
                  <div key={k} className="bg-white/5 rounded-xl p-4 border border-white/10 hover:bg-white/10 transition-colors flex flex-col sm:flex-row sm:items-start justify-between gap-4">
                    <span className="text-sm font-bold uppercase tracking-widest text-[#849495] sm:w-1/3 pt-0.5">{k.replace(/_/g," ")}</span>
                    <div className="text-sm text-[#00dbe9] sm:w-2/3 flex sm:justify-end">
                      <div className="text-left w-full sm:w-auto">
                        <SmartValue value={v} />
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </GlassCard>
          )}
        </div>

        {/* ══ 2. ANALYSE DE MARCHÉ ══ */}
        {(research.analyse_marche || research.analyse_audience || research.contexte_local || research.recommandations_strategiques) && (
          <>
            <SectionDivider label="Analyse de Marché" />
            <div className="space-y-4">

              {(research.analyse_marche?.opportunites || research.analyse_marche?.defis) && (
                <Collapsible title="Opportunités & Défis" defaultOpen>
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-6 pt-2">
                    {research.analyse_marche?.opportunites && (
                      <div>
                        <CardLabel>Opportunités</CardLabel>
                        <div className="bg-[#00dbe9]/5 border border-[#00dbe9]/15 rounded-xl p-4 mt-2">
                          <SmartValue value={research.analyse_marche.opportunites} color="#00dbe9" />
                        </div>
                      </div>
                    )}
                    {research.analyse_marche?.defis && (
                      <div>
                        <CardLabel>Défis</CardLabel>
                        <div className="bg-[#7000ff]/5 border border-[#7000ff]/15 rounded-xl p-4 mt-2">
                          <SmartValue value={research.analyse_marche.defis} color="#d1bcff" />
                        </div>
                      </div>
                    )}
                  </div>
                </Collapsible>
              )}

              {research.analyse_marche?.tendances_secteur && (
                <GlassCard>
                  <CardLabel>Tendances du Secteur</CardLabel>
                  <div className="mt-3">
                    <SmartValue value={research.analyse_marche.tendances_secteur} />
                  </div>
                </GlassCard>
              )}

              {research.analyse_audience && (
                <GlassCard>
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-6">
                    {research.analyse_audience.profil_cible && (
                      <div>
                        <CardLabel>Profil de la Cible</CardLabel>
                        <div className="mt-2">
                          <SmartValue value={research.analyse_audience.profil_cible} />
                        </div>
                      </div>
                    )}
                    {research.analyse_audience.plateformes_recommandees && (
                      <div>
                        <CardLabel>Plateformes Recommandées</CardLabel>
                        <div className="flex flex-wrap gap-2 mt-2">
                          {Array.isArray(research.analyse_audience.plateformes_recommandees)
                            ? research.analyse_audience.plateformes_recommandees.map((p, i) => <Pill key={i} accent>{p}</Pill>)
                            : <SmartValue value={research.analyse_audience.plateformes_recommandees} color="#00dbe9" />
                          }
                        </div>
                      </div>
                    )}
                  </div>
                </GlassCard>
              )}

              {(research.contexte_local || research.recommandations_strategiques) && (
                <Collapsible title="Contexte Local & Recommandations">
                  <div className="space-y-5 pt-2">
                    {research.contexte_local && (
                      <div>
                        <CardLabel>Spécificités Locales</CardLabel>
                        <SmartValue value={research.contexte_local.specificites || research.contexte_local} />
                      </div>
                    )}
                    {research.recommandations_strategiques && (
                      <div>
                        <CardLabel>Recommandations Stratégiques</CardLabel>
                        <SmartValue value={research.recommandations_strategiques} />
                      </div>
                    )}
                  </div>
                </Collapsible>
              )}

            </div>
          </>
        )}

        {/* ══ 3. CANAUX ET DISTRIBUTION ══ */}
        {(channels.canaux_principaux || strategy.canaux) && (
          <>
            <SectionDivider label="Distribution" />
            <div className="space-y-4">
              <GlassCard>
                <CardLabel>Canaux Principaux</CardLabel>
                <div className="flex flex-wrap gap-2 mt-3">
                  {Array.isArray(channels.canaux_principaux || strategy.canaux) 
                    ? (channels.canaux_principaux || strategy.canaux).map((c,i) => <Pill key={i} accent>{c}</Pill>)
                    : <SmartValue value={channels.canaux_principaux || strategy.canaux} />
                  }
                </div>
              </GlassCard>

              {channels.budget_par_canal && Object.keys(channels.budget_par_canal).length > 0 && (
                <GlassCard>
                  <CardLabel>Budget Par Canal</CardLabel>
                  <div className="flex flex-col gap-3 mt-4">
                    {Object.entries(channels.budget_par_canal).map(([k,v]) => (
                      <div key={k} className="bg-white/5 rounded-xl p-4 border border-white/10 hover:bg-white/10 transition-colors flex flex-col sm:flex-row sm:items-start justify-between gap-4">
                        <span className="block text-sm font-bold uppercase tracking-widest text-[#849495] sm:w-1/3 pt-0.5">{k.replace(/_/g," ")}</span>
                        <div className="text-sm text-[#dae2fd] sm:w-2/3 flex sm:justify-end">
                          <div className="text-left w-full sm:w-auto">
                            <SmartValue value={v} />
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                </GlassCard>
              )}
            </div>
          </>
        )}

        {/* ══ 4. LIGNE ÉDITORIALE ══ */}
        <SectionDivider label="Ligne Éditoriale" />
        <div className="space-y-4">
          <Collapsible title="Idées de contenu recommandées" defaultOpen>
            <div className="pt-2">
              <SmartValue value={strategy.idees_contenu} />
            </div>
          </Collapsible>
          
          {content_plan.formats_recommandes && (
            <Collapsible title="Formats recommandés">
              <div className="pt-2">
                <SmartValue value={content_plan.formats_recommandes} />
              </div>
            </Collapsible>
          )}
        </div>

        {/* ══ 5. PLANNING ══ */}
        {((content_plan.plan_hebdomadaire && Object.keys(content_plan.plan_hebdomadaire).length > 0) || schedule.horaires_optimaux) && (
          <>
            <SectionDivider label="Planning de Publication" />
            <div className="space-y-4">
              {content_plan.plan_hebdomadaire && Object.keys(content_plan.plan_hebdomadaire).length > 0 && (
                <Collapsible title="Plan Hebdomadaire" defaultOpen>
                  <div className="space-y-6 pt-2">
                    {Object.entries(content_plan.plan_hebdomadaire).map(([jour, actions]) => (
                      <div key={jour} className="relative pl-4 border-l-2 border-white/10">
                        <div className="absolute w-3 h-3 bg-[#00dbe9] rounded-full -left-[7px] top-1 shadow-[0_0_10px_rgba(0,219,233,0.5)]" />
                        <h4 className="text-sm font-bold uppercase tracking-widest text-[#00dbe9] mb-3">{jour}</h4>
                        <SmartValue value={actions} />
                      </div>
                    ))}
                  </div>
                </Collapsible>
              )}

              {schedule.horaires_optimaux && Object.keys(schedule.horaires_optimaux).length > 0 && (
                <GlassCard>
                  <CardLabel>Horaires Optimaux</CardLabel>
                  <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-4 mt-4">
                    {Object.entries(schedule.horaires_optimaux).map(([k,v]) => (
                      <div key={k} className="bg-black/20 p-4 rounded-xl border border-white/5 flex flex-col gap-2">
                        <span className="text-xs uppercase tracking-wider text-[#849495]">{k.replace(/_/g," ")}</span>
                        <SmartValue value={v} color="#fff" />
                      </div>
                    ))}
                  </div>
                </GlassCard>
              )}
            </div>
          </>
        )}

        {/* ══ 6. EXEMPLES DE CONTENU ══ */}
        {content && Object.keys(content).length > 0 && (
          <>
            <SectionDivider label="Exemples Prêts à Poster" />
            <div className="space-y-6">
              
              {content.facebook_post && (
                <GlassCard glow>
                  <div className="flex items-center gap-3 mb-4">
                    <div className="w-8 h-8 rounded bg-[#1877F2]/20 flex items-center justify-center text-[#1877F2] font-bold">F</div>
                    <h3 className="font-bold text-lg">Post Facebook / Instagram</h3>
                  </div>
                  <div className="bg-white/5 p-5 rounded-xl border border-white/10 whitespace-pre-wrap font-medium text-[15px] leading-relaxed">
                    {content.facebook_post.texte || <SmartValue value={content.facebook_post} />}
                  </div>
                  {content.facebook_post.hashtags && Array.isArray(content.facebook_post.hashtags) && (
                    <div className="flex flex-wrap gap-2 mt-4">
                      {content.facebook_post.hashtags.map((h, i) => (
                        <span key={i} className="text-[#00dbe9] text-sm font-semibold">#{String(h).replace(/^#+/, "")}</span>
                      ))}
                    </div>
                  )}
                  {content.facebook_post.conseil && (
                    <div className="mt-4 p-3 rounded-lg bg-[#00dbe9]/10 border border-[#00dbe9]/20 text-sm text-[#00dbe9] flex gap-3 items-start">
                      <span className="text-lg leading-none">💡</span>
                      <p>{content.facebook_post.conseil}</p>
                    </div>
                  )}
                </GlassCard>
              )}

              {content.tiktok_script && (
                <GlassCard>
                  <div className="flex items-center gap-3 mb-4">
                    <div className="w-8 h-8 rounded bg-black flex items-center justify-center text-white font-bold border border-white/20">T</div>
                    <h3 className="font-bold text-lg">Script TikTok / Reels</h3>
                  </div>
                  <div className="space-y-4">
                    {content.tiktok_script.hook && (
                      <div>
                        <span className="text-xs uppercase tracking-widest text-[#849495] font-semibold mb-1 block">Hook (Les 3 premières secondes)</span>
                        <p className="bg-[#ff0050]/10 border border-[#ff0050]/20 p-3 rounded-xl text-white font-bold">
                          {content.tiktok_script.hook}
                        </p>
                      </div>
                    )}
                    {content.tiktok_script.contenu && (
                      <div>
                        <span className="text-xs uppercase tracking-widest text-[#849495] font-semibold mb-1 block">Contenu principal</span>
                        <p className="bg-white/5 border border-white/10 p-4 rounded-xl text-white/90 whitespace-pre-wrap leading-relaxed">
                          {content.tiktok_script.contenu}
                        </p>
                      </div>
                    )}
                    {content.tiktok_script.cta && (
                      <div>
                        <span className="text-xs uppercase tracking-widest text-[#849495] font-semibold mb-1 block">Appel à l'action (CTA)</span>
                        <p className="bg-[#00f2fe]/10 border border-[#00f2fe]/20 p-3 rounded-xl text-[#00f2fe] font-bold">
                          {content.tiktok_script.cta}
                        </p>
                      </div>
                    )}
                    {!content.tiktok_script.hook && !content.tiktok_script.contenu && (
                      <SmartValue value={content.tiktok_script} />
                    )}
                  </div>
                </GlassCard>
              )}

              {content.whatsapp_message && (
                <GlassCard>
                  <div className="flex items-center gap-3 mb-4">
                    <div className="w-8 h-8 rounded bg-[#25D366]/20 flex items-center justify-center text-[#25D366] font-bold">W</div>
                    <h3 className="font-bold text-lg">Message WhatsApp</h3>
                  </div>
                  <div className="bg-[#25D366]/5 p-5 rounded-xl border border-[#25D366]/20 whitespace-pre-wrap font-medium text-[15px] leading-relaxed">
                    {content.whatsapp_message.texte || <SmartValue value={content.whatsapp_message} />}
                  </div>
                  {content.whatsapp_message.conseil && (
                    <div className="mt-4 p-3 rounded-lg bg-[#25D366]/10 border border-[#25D366]/20 text-sm text-[#25D366] flex gap-3 items-start">
                      <span className="text-lg leading-none">💡</span>
                      <p>{content.whatsapp_message.conseil}</p>
                    </div>
                  )}
                </GlassCard>
              )}

            </div>
          </>
        )}

        {/* Footer actions */}
        {!hideNewBriefButton && (
          <div className="mt-20 text-center">
            <button
              onClick={onReset}
              className="inline-flex items-center justify-center px-8 py-4 rounded-full font-bold text-base tracking-wide text-white transition-all hover:scale-105 hover:shadow-[0_0_30px_rgba(0,219,233,0.4)]"
              style={{ background: "linear-gradient(135deg, #00dbe9, #7000ff)" }}
            >
              ← Lancer une nouvelle stratégie
            </button>
          </div>
        )}

      </div>

    </div>

    <ChatBot
      strategy={results?.strategy || {}}
      brief={brief}
      nomBusiness={
        results?.nom_business ||
        results?.strategy?.nom_business ||
        brief?.nom_business ||
        "votre business"
      }
    />
    </>
  )
}