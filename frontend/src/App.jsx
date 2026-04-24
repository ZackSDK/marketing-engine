import { useState } from "react"
import BriefForm from "./components/BriefForm"
import StrategyResult from "./components/StrategyResult"
import { generateStrategy, generateContent, generateChannels, generateContentPlan, generateSchedule } from "./api/strategy"

export default function App() {
  const [results, setResults] = useState(null)
  const [loading, setLoading] = useState(false)
  const [loadingStep, setLoadingStep] = useState("")
  const [error, setError] = useState(null)

  const handleSubmit = async (brief) => {
    setLoading(true)
    setError(null)
    try {
      setLoadingStep("Génération de la stratégie...")
      const strategy = await generateStrategy(brief)

      setLoadingStep("Sélection des canaux...")
      const channels = await generateChannels(strategy)

      setLoadingStep("Planification du contenu...")
      const content_plan = await generateContentPlan(strategy, channels)

      setLoadingStep("Programmation des horaires...")
      const schedule = await generateSchedule(strategy, channels, content_plan)

      setLoadingStep("Génération du contenu Darija...")
      const content = await generateContent(strategy)

      setResults({ strategy, channels, content_plan, schedule, content })

    } catch (err) {
      setError("Erreur lors de la génération. Vérifie que le backend tourne.")
    } finally {
      setLoading(false)
      setLoadingStep("")
    }
  }

  if (error) return (
    <div className="min-h-screen bg-zinc-950 flex items-center justify-center">
      <div className="text-center">
        <p className="text-red-400 mb-4">{error}</p>
        <button onClick={() => setError(null)} className="text-zinc-400 hover:text-white text-sm">
          ← Réessayer
        </button>
      </div>
    </div>
  )

  if (loading) return (
    <div className="min-h-screen bg-zinc-950 flex items-center justify-center">
      <div className="text-center">
        <div className="text-emerald-400 text-2xl mb-4">⚡</div>
        <p className="text-white font-bold mb-2">Génération en cours...</p>
        <p className="text-zinc-400 text-sm">{loadingStep}</p>
      </div>
    </div>
  )

  if (results) return (
    <StrategyResult
      results={results}
      onReset={() => setResults(null)}
    />
  )

  return <BriefForm onSubmit={handleSubmit} loading={loading} />
}