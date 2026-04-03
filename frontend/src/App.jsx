import { useState } from "react"
import BriefForm from "./components/BriefForm"
import StrategyResult from "./components/StrategyResult"
import { generateStrategy } from "./api/strategy"

export default function App() {
  const [strategy, setStrategy] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  const handleSubmit = async (brief) => {
    setLoading(true)
    setError(null)
    try {
      const result = await generateStrategy(brief)
      setStrategy(result)
    // eslint-disable-next-line no-unused-vars
    } catch (err) {
      setError("Erreur lors de la génération. Vérifie que le backend tourne.")
    } finally {
      setLoading(false)
    }
  }

  if (error) return (
    <div className="min-h-screen bg-zinc-950 flex items-center justify-center">
      <div className="text-center">
        <p className="text-red-400 mb-4">{error}</p>
        <button
          onClick={() => setError(null)}
          className="text-zinc-400 hover:text-white text-sm"
        >
          ← Réessayer
        </button>
      </div>
    </div>
  )

  if (strategy) return (
    <StrategyResult
      strategy={strategy}
      onReset={() => setStrategy(null)}
    />
  )

  return <BriefForm onSubmit={handleSubmit} loading={loading} />
}