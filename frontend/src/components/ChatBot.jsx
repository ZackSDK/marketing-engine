import { useState, useRef, useEffect } from "react"
import { sendChatMessage } from "../api/strategy"

const QUICK_SUGGESTIONS = [
  "💡 Comment améliorer mon contenu TikTok ?",
  "📅 Meilleur moment pour poster ?",
  "🎯 Comment cibler plus de clients ?",
]

function TypingIndicator() {
  return (
    <div style={{ display: "flex", alignItems: "center", gap: "4px", padding: "10px 14px", background: "rgba(255,255,255,0.08)", borderRadius: "16px 16px 16px 4px", width: "fit-content" }}>
      <style>{`
        @keyframes dotBounce {
          0%, 80%, 100% { transform: translateY(0); opacity: 0.4; }
          40% { transform: translateY(-6px); opacity: 1; }
        }
      `}</style>
      {[0, 1, 2].map(i => (
        <div key={i} style={{ width: "6px", height: "6px", borderRadius: "50%", background: "#00dbe9", animation: `dotBounce 1.2s ease-in-out ${i * 0.2}s infinite` }} />
      ))}
    </div>
  )
}

function ChatMessage({ msg }) {
  const isUser = msg.role === "user"
  return (
    <div style={{ display: "flex", justifyContent: isUser ? "flex-end" : "flex-start", marginBottom: "10px", animation: "msgFadeIn 0.25s ease-out" }}>
      <div style={{
        maxWidth: "80%",
        padding: "10px 14px",
        borderRadius: isUser ? "16px 16px 4px 16px" : "16px 16px 16px 4px",
        background: isUser ? "linear-gradient(135deg, #00dbe9, #00b8c9)" : "rgba(255,255,255,0.08)",
        color: isUser ? "#0b1326" : "#dae2fd",
        fontSize: "13.5px",
        lineHeight: "1.55",
        fontWeight: isUser ? "500" : "400",
        whiteSpace: "pre-wrap",
        wordBreak: "break-word",
      }}>
        {msg.content}
      </div>
    </div>
  )
}

export default function ChatBot({ strategy = {}, brief = {}, nomBusiness = "votre business", openTrigger = 0 }) {
  const [isOpen, setIsOpen] = useState(false)

  useEffect(() => {
    if (openTrigger > 0) setIsOpen(true)
  }, [openTrigger])
  const [messages, setMessages] = useState([])
  const [input, setInput] = useState("")
  const [isLoading, setIsLoading] = useState(false)
  const [hasGreeted, setHasGreeted] = useState(false)
  const messagesEndRef = useRef(null)
  const inputRef = useRef(null)

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages, isLoading])

  useEffect(() => {
    if (isOpen && !hasGreeted) {
      setHasGreeted(true)
      setMessages([{
        role: "assistant",
        content: `Salam ! Ana Dali, ton assistant marketing 🤖\nJ'ai analysé ta stratégie pour ${nomBusiness}.\nPose-moi n'importe quelle question sur ta campagne, ou demande-moi des modifications !`,
      }])
    }
    if (isOpen) {
      setTimeout(() => inputRef.current?.focus(), 150)
    }
  }, [isOpen, hasGreeted, nomBusiness])

  const sendMessage = async (text) => {
    const trimmed = (text || input).trim()
    if (!trimmed || isLoading) return

    const userMsg = { role: "user", content: trimmed }
    const newMessages = [...messages, userMsg]
    setMessages(newMessages)
    setInput("")
    setIsLoading(true)

    try {
      const historyToSend = newMessages.slice(-10)
      const response = await sendChatMessage(trimmed, historyToSend, strategy, brief)
      setMessages(prev => [...prev, { role: "assistant", content: response }])
    } catch {
      setMessages(prev => [...prev, {
        role: "assistant",
        content: "Désolé, une erreur s'est produite. Réessaie dans quelques instants.",
      }])
    } finally {
      setIsLoading(false)
    }
  }

  const handleKeyDown = (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault()
      sendMessage()
    }
  }

  return (
    <>
      <style>{`
        @keyframes chatPulse {
          0%, 100% { box-shadow: 0 0 0 0 rgba(0,219,233,0.4), 0 4px 20px rgba(0,0,0,0.4); }
          50% { box-shadow: 0 0 0 8px rgba(0,219,233,0), 0 4px 20px rgba(0,0,0,0.4); }
        }
        @keyframes chatSlideUp {
          from { opacity: 0; transform: translateY(20px) scale(0.97); }
          to { opacity: 1; transform: translateY(0) scale(1); }
        }
        @keyframes msgFadeIn {
          from { opacity: 0; transform: translateY(8px); }
          to { opacity: 1; transform: translateY(0); }
        }
      `}</style>

      {/* Bouton flottant */}
      {!isOpen && (
        <button
          onClick={() => setIsOpen(true)}
          title="Discuter avec Dali"
          style={{
            position: "fixed",
            bottom: "28px",
            right: "28px",
            zIndex: 9999,
            width: "56px",
            height: "56px",
            borderRadius: "50%",
            border: "none",
            cursor: "pointer",
            background: "linear-gradient(135deg, #00dbe9, #7000ff)",
            fontSize: "22px",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            animation: "chatPulse 2.5s ease-in-out infinite",
            transition: "transform 0.2s",
          }}
          onMouseEnter={e => e.currentTarget.style.transform = "scale(1.1)"}
          onMouseLeave={e => e.currentTarget.style.transform = "scale(1)"}
        >
          💬
        </button>
      )}

      {/* Fenêtre de chat */}
      {isOpen && (
        <div style={{
          position: "fixed",
          bottom: "28px",
          right: "28px",
          zIndex: 9999,
          width: "380px",
          height: "520px",
          borderRadius: "20px",
          display: "flex",
          flexDirection: "column",
          overflow: "hidden",
          background: "rgba(11, 19, 38, 0.97)",
          backdropFilter: "blur(24px)",
          WebkitBackdropFilter: "blur(24px)",
          border: "1px solid rgba(0,219,233,0.15)",
          boxShadow: "0 8px 40px rgba(0,0,0,0.6), 0 0 0 1px rgba(255,255,255,0.04)",
          animation: "chatSlideUp 0.25s ease-out",
        }}>

          {/* Header */}
          <div style={{
            padding: "14px 18px",
            background: "linear-gradient(135deg, rgba(0,219,233,0.15), rgba(112,0,255,0.15))",
            borderBottom: "1px solid rgba(255,255,255,0.06)",
            display: "flex",
            alignItems: "center",
            justifyContent: "space-between",
            flexShrink: 0,
          }}>
            <div style={{ display: "flex", alignItems: "center", gap: "10px" }}>
              <div style={{
                width: "36px", height: "36px", borderRadius: "50%",
                background: "linear-gradient(135deg, #00dbe9, #7000ff)",
                display: "flex", alignItems: "center", justifyContent: "center",
                fontSize: "16px", flexShrink: 0,
              }}>🤖</div>
              <div>
                <div style={{ color: "#dae2fd", fontWeight: "700", fontSize: "14px", lineHeight: "1.2" }}>
                  Dali — Assistant Marketing DZ
                </div>
                <div style={{ display: "flex", alignItems: "center", gap: "5px", marginTop: "2px" }}>
                  <div style={{ width: "6px", height: "6px", borderRadius: "50%", background: "#00dbe9", boxShadow: "0 0 4px #00dbe9" }} />
                  <span style={{ color: "#00dbe9", fontSize: "11px" }}>En ligne</span>
                </div>
              </div>
            </div>
            <button
              onClick={() => setIsOpen(false)}
              style={{ background: "none", border: "none", cursor: "pointer", color: "#849495", fontSize: "18px", padding: "4px", lineHeight: 1, borderRadius: "6px", transition: "color 0.15s" }}
              onMouseEnter={e => e.currentTarget.style.color = "#dae2fd"}
              onMouseLeave={e => e.currentTarget.style.color = "#849495"}
            >✕</button>
          </div>

          {/* Messages */}
          <div style={{ flex: 1, overflowY: "auto", padding: "14px 14px 8px", display: "flex", flexDirection: "column", scrollbarWidth: "thin", scrollbarColor: "rgba(0,219,233,0.15) transparent" }}>
            {messages.map((msg, i) => <ChatMessage key={i} msg={msg} />)}
            {isLoading && (
              <div style={{ display: "flex", justifyContent: "flex-start", marginBottom: "10px" }}>
                <TypingIndicator />
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>

          {/* Suggestions rapides */}
          {messages.length <= 1 && !isLoading && (
            <div style={{ padding: "0 12px 8px", display: "flex", flexDirection: "column", gap: "5px", flexShrink: 0 }}>
              {QUICK_SUGGESTIONS.map((s, i) => (
                <button
                  key={i}
                  onClick={() => sendMessage(s)}
                  style={{
                    textAlign: "left",
                    background: "rgba(0,219,233,0.05)",
                    border: "1px solid rgba(0,219,233,0.15)",
                    borderRadius: "10px",
                    padding: "7px 12px",
                    color: "#849495",
                    fontSize: "12px",
                    cursor: "pointer",
                    transition: "all 0.15s",
                  }}
                  onMouseEnter={e => { e.currentTarget.style.background = "rgba(0,219,233,0.1)"; e.currentTarget.style.color = "#dae2fd" }}
                  onMouseLeave={e => { e.currentTarget.style.background = "rgba(0,219,233,0.05)"; e.currentTarget.style.color = "#849495" }}
                >
                  {s}
                </button>
              ))}
            </div>
          )}

          {/* Input */}
          <div style={{
            padding: "10px 12px",
            borderTop: "1px solid rgba(255,255,255,0.06)",
            display: "flex",
            gap: "8px",
            alignItems: "flex-end",
            flexShrink: 0,
          }}>
            <textarea
              ref={inputRef}
              value={input}
              onChange={e => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder="Écrire un message..."
              rows={1}
              disabled={isLoading}
              style={{
                flex: 1,
                background: "rgba(255,255,255,0.05)",
                border: "1px solid rgba(0,219,233,0.2)",
                borderRadius: "12px",
                padding: "9px 12px",
                color: "#dae2fd",
                fontSize: "13.5px",
                outline: "none",
                resize: "none",
                fontFamily: "inherit",
                lineHeight: "1.4",
                maxHeight: "80px",
                overflowY: "auto",
                transition: "border-color 0.15s",
                scrollbarWidth: "none",
              }}
              onFocus={e => e.target.style.borderColor = "rgba(0,219,233,0.5)"}
              onBlur={e => e.target.style.borderColor = "rgba(0,219,233,0.2)"}
            />
            <button
              onClick={() => sendMessage()}
              disabled={isLoading || !input.trim()}
              style={{
                width: "36px",
                height: "36px",
                borderRadius: "50%",
                border: "none",
                cursor: isLoading || !input.trim() ? "not-allowed" : "pointer",
                background: isLoading || !input.trim() ? "rgba(0,219,233,0.15)" : "linear-gradient(135deg, #00dbe9, #7000ff)",
                color: isLoading || !input.trim() ? "rgba(0,219,233,0.4)" : "#0b1326",
                fontSize: "15px",
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                flexShrink: 0,
                transition: "all 0.15s",
              }}
            >
              ➤
            </button>
          </div>
        </div>
      )}
    </>
  )
}
