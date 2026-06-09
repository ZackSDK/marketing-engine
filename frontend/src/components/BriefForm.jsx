import { useState } from "react"

/* ── Animated mesh background ── */
function MeshBackground() {
  return (
    <div className="fixed inset-0 -z-10 overflow-hidden">
      <div className="absolute inset-0" style={{ background: "#0b1326" }} />
      <div
        className="absolute rounded-full blur-3xl opacity-20"
        style={{
          width: "600px", height: "600px",
          background: "radial-gradient(circle, #00f0ff 0%, transparent 70%)",
          top: "-120px", left: "-120px",
          animation: "orbFloat1 20s ease-in-out infinite",
        }}
      />
      <div
        className="absolute rounded-full blur-3xl opacity-15"
        style={{
          width: "500px", height: "500px",
          background: "radial-gradient(circle, #7000ff 0%, transparent 70%)",
          bottom: "5%", right: "-80px",
          animation: "orbFloat2 25s ease-in-out infinite",
        }}
      />
      <div
        className="absolute rounded-full blur-3xl opacity-10"
        style={{
          width: "350px", height: "350px",
          background: "radial-gradient(circle, #f4ccff 0%, transparent 70%)",
          top: "50%", left: "50%",
          animation: "orbFloat3 18s ease-in-out infinite",
        }}
      />
      <style>{`
        @keyframes orbFloat1 {
          0%,100% { transform: translate(0,0) scale(1); }
          33% { transform: translate(60px,40px) scale(1.05); }
          66% { transform: translate(-30px,80px) scale(0.95); }
        }
        @keyframes orbFloat2 {
          0%,100% { transform: translate(0,0) scale(1); }
          40% { transform: translate(-80px,-50px) scale(1.08); }
          70% { transform: translate(40px,30px) scale(0.92); }
        }
        @keyframes orbFloat3 {
          0%,100% { transform: translate(0,0) scale(1); }
          50% { transform: translate(-60px,60px) scale(1.1); }
        }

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
        .glass-input option { background: #131b2e; color: #dae2fd; }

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

/* ── Glass field wrapper ── */
function Field({ label, children, optional = false }) {
  return (
    <div>
      <label
        className="block mb-2 text-xs uppercase tracking-widest"
        style={{ fontFamily: "'Space Grotesk', monospace", color: "#849495", letterSpacing: "0.1em" }}
      >
        {label}
        {optional && (
          <span className="ml-2 normal-case" style={{ color: "#3b494b", fontSize: "10px", letterSpacing: "0.05em" }}>
            optionnel
          </span>
        )}
      </label>
      {children}
    </div>
  )
}

/* ── Loading state orbital spinner ── */
function OrbitalLoader({ step }) {
  return (
    <div className="fixed inset-0 flex flex-col items-center justify-center" style={{ background: "#0b1326" }}>
      <MeshBackground />
      <div className="relative w-20 h-20 mb-8">
        {/* outer ring */}
        <div
          className="absolute inset-0 rounded-full"
          style={{
            border: "2px solid transparent",
            borderTopColor: "#00dbe9",
            borderRightColor: "rgba(0,219,233,0.2)",
            animation: "spin 1.4s linear infinite",
          }}
        />
        {/* inner ring */}
        <div
          className="absolute rounded-full"
          style={{
            inset: "8px",
            border: "2px solid transparent",
            borderTopColor: "#7000ff",
            borderLeftColor: "rgba(112,0,255,0.2)",
            animation: "spinRev 1s linear infinite",
          }}
        />
        {/* center dot */}
        <div
          className="absolute rounded-full"
          style={{
            inset: "34%",
            background: "#00dbe9",
            boxShadow: "0 0 12px rgba(0,240,255,0.6)",
            animation: "pulse 1.4s ease-in-out infinite",
          }}
        />
        <style>{`
          @keyframes spin { to { transform: rotate(360deg); } }
          @keyframes spinRev { to { transform: rotate(-360deg); } }
          @keyframes pulse { 0%,100% { opacity: 1; transform: scale(1); } 50% { opacity: 0.5; transform: scale(0.7); } }
        `}</style>
      </div>
      <p className="text-lg font-bold mb-2" style={{ color: "#dbfcff", fontFamily: "'Inter', sans-serif" }}>
        Génération en cours...
      </p>
      <p className="text-sm" style={{ color: "#849495", fontFamily: "'Space Grotesk', monospace" }}>{step}</p>
    </div>
  )
}

/* ══════════════════════════════════════════
   MAIN COMPONENT
══════════════════════════════════════════ */
const validateForm = (data) => {
  const errors = []
  if (!data.secteur) errors.push("Le secteur est obligatoire")
  if (!data.nom_business) errors.push("Le nom du business est obligatoire")
  if (!data.ville) errors.push("La ville est obligatoire")
  if (!data.cible) errors.push("La cible est obligatoire")
  if (!data.budget || data.budget < 1000) errors.push("Le budget minimum est 1000 DZD")
  if (!data.objectif) errors.push("L'objectif est obligatoire")
  return errors
}

export default function BriefForm({ onSubmit, loading, loadingStep = "" }) {
  const [formErrors, setFormErrors] = useState([])

  const handleSubmit = (e) => {
    e.preventDefault()
    const form = e.target
    const data = {
      secteur: form.secteur.value,
      nom_business: form.nom_business.value,
      type_business: form.type_business.value,
      produits: form.produits.value,
      prix_moyen: form.prix_moyen.value,
      ville: form.ville.value,
      cible: form.cible.value,
      budget: parseInt(form.budget.value),
      objectif: form.objectif.value,
      situation: form.situation.value,
      reseaux_existants: form.reseaux_existants.value,
      description: form.description.value,
    }
    const errors = validateForm(data)
    if (errors.length > 0) {
      setFormErrors(errors)
      return
    }
    setFormErrors([])
    onSubmit(data)
  }

  if (loading) return <OrbitalLoader step={loadingStep} />

  return (
    <>
      <link
        href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&family=Space+Grotesk:wght@400;600&display=swap"
        rel="stylesheet"
      />
      <MeshBackground />

      <div
        className="relative min-h-screen flex items-center justify-center px-4 py-14"
        style={{ fontFamily: "'Inter', sans-serif" }}
      >
        <div className="w-full max-w-xl">

          {/* ── Header ── */}
          <div className="mb-10">
            <p
              className="text-xs mb-4 uppercase tracking-widest"
              style={{ fontFamily: "'Space Grotesk', monospace", color: "#00dbe9", letterSpacing: "0.14em" }}
            >
              Marketing Engine DZ
            </p>
            <h1
              className="text-4xl font-extrabold leading-tight mb-3"
              style={{ color: "#dbfcff", letterSpacing: "-0.02em" }}
            >
              Génère ta stratégie{" "}
              <span
                style={{
                  background: "linear-gradient(90deg, #00f0ff, #d1bcff)",
                  WebkitBackgroundClip: "text",
                  WebkitTextFillColor: "transparent",
                }}
              >
                en quelques minutes.
              </span>
            </h1>
            <p className="text-sm" style={{ color: "#849495" }}>
              Plus tu donnes de détails, plus la stratégie sera précise.
            </p>
          </div>

          {/* ── Form card ── */}
          <div
            className="rounded-2xl p-6"
            style={{
              background: "rgba(255,255,255,0.03)",
              backdropFilter: "blur(24px)",
              WebkitBackdropFilter: "blur(24px)",
              border: "1px solid rgba(255,255,255,0.07)",
              boxShadow: "inset 0 1px 0 rgba(255,255,255,0.06)",
            }}
          >
            <form onSubmit={handleSubmit} className="space-y-5">

              {/* Secteur + Nom */}
              <div className="grid grid-cols-2 gap-4">
                <Field label="Secteur">
                  <input
                    name="secteur"
                    placeholder="Restaurant, Vêtements..."
                    required
                    className="glass-input"
                  />
                </Field>
                <Field label="Nom du business">
                  <input
                    name="nom_business"
                    placeholder="Chez Karim, Boutique Nour..."
                    required
                    className="glass-input"
                  />
                </Field>
              </div>

              {/* Type */}
              <Field label="Type de business">
                <select name="type_business" required className="glass-input">
                  <option value="">Choisir...</option>
                  <option value="boutique_physique">Boutique physique</option>
                  <option value="vente_en_ligne">Vente en ligne</option>
                  <option value="les_deux">Physique + En ligne</option>
                  <option value="service">Prestation de service</option>
                  <option value="restaurant">Restaurant / Café</option>
                </select>
              </Field>

              {/* Produits */}
              <Field label="Produits / Services">
                <textarea
                  name="produits"
                  placeholder="Burgers, pizzas, plats algériens... ou Robes, hijabs, accessoires..."
                  required
                  rows={2}
                  className="glass-input"
                  style={{ resize: "none" }}
                />
              </Field>

              {/* Prix + Ville */}
              <div className="grid grid-cols-2 gap-4">
                <Field label="Prix moyen (DZD)">
                  <input
                    name="prix_moyen"
                    placeholder="800 DZD"
                    required
                    className="glass-input"
                  />
                </Field>
                <Field label="Ville">
                  <input
                    name="ville"
                    placeholder="Alger, Oran, Béjaïa..."
                    required
                    className="glass-input"
                  />
                </Field>
              </div>

              {/* Cible */}
              <Field label="Cible">
                <input
                  name="cible"
                  placeholder="Femmes 25-40 ans, étudiants, familles..."
                  required
                  className="glass-input"
                />
              </Field>

              {/* Situation */}
              <Field label="Situation actuelle">
                <select name="situation" required className="glass-input">
                  <option value="">Choisir...</option>
                  <option value="nouveau_lancement">Nouveau lancement</option>
                  <option value="existant_pas_reseaux">Business existant sans réseaux sociaux</option>
                  <option value="existant_avec_reseaux">Business existant avec réseaux sociaux</option>
                  <option value="relancement">Relancement / Repositionnement</option>
                </select>
              </Field>

              {/* Réseaux */}
              <Field label="Réseaux sociaux existants" optional>
                <input
                  name="reseaux_existants"
                  placeholder="Instagram 2k abonnés, Facebook 500 likes..."
                  className="glass-input"
                />
              </Field>

              {/* Budget */}
              <Field label="Budget marketing (DZD)">
                <input
                  name="budget"
                  type="number"
                  placeholder="50000"
                  required
                  className="glass-input"
                />
              </Field>

              {/* Objectif */}
              <Field label="Objectif principal">
                <textarea
                  name="objectif"
                  placeholder="Attirer plus de clients le soir, lancer ma boutique en ligne, augmenter mes ventes pendant Ramadan..."
                  required
                  rows={3}
                  className="glass-input"
                  style={{ resize: "none" }}
                />
              </Field>

             <Field label="Description détaillée" optional>
  <textarea
    name="description"
    placeholder="Décrivez votre emplacement, vos points de différence, votre ambiance, vos services spéciaux, ce qui vous rend unique par rapport à la concurrence..."
    rows={4}
    className="glass-input"
    style={{ resize: "none" }}
  />
</Field>
      

              {/* Divider */}
              <div className="h-px" style={{ background: "rgba(255,255,255,0.06)" }} />

              {formErrors.length > 0 && (
                <div style={{ background: "rgba(255,60,60,0.08)", border: "1px solid rgba(255,60,60,0.2)", borderRadius: "10px", padding: "12px 16px" }}>
                  {formErrors.map((err, i) => (
                    <p key={i} className="text-sm" style={{ color: "#ff6b6b", fontFamily: "'Space Grotesk', monospace" }}>• {err}</p>
                  ))}
                </div>
              )}

              <button type="submit" className="btn-primary">
                Générer la stratégie →
              </button>

            </form>
          </div>

          {/* Footer hint */}
          <p className="text-center text-xs mt-6" style={{ color: "#3b494b", fontFamily: "'Space Grotesk', monospace" }}>
            Propulsé par Mistral · LangGraph · Qdrant
          </p>

        </div>
      </div>
    </>
  )
}