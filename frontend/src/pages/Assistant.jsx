import { useEffect, useRef, useState } from 'react'
import { motion } from 'framer-motion'
import { Sparkles, Send, Bot, User as UserIcon } from 'lucide-react'
import { assistantService } from '../services/assistantService'
import { useAuth } from '../context/AuthContext'
import MovieCard from '../components/ui/MovieCard'

const SUGGESTED_PROMPTS = [
  'Suggest a comedy under 2 hours',
  'Show highly rated thrillers',
  'Recommend a movie similar to Nightfall Horizon',
  'I want something scary and spooky',
  'Recommend a feel-good movie',
]

function AssistantBubble({ message }) {
  return (
    <div className="flex gap-3">
      <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-[var(--color-gold)]/10 text-[var(--color-gold)]">
        <Bot size={16} />
      </div>
      <div className="max-w-2xl">
        <div className="glass-panel rounded-2xl rounded-tl-sm px-4 py-3 text-sm text-slate-200">
          {message.reply}
        </div>
        {message.results?.length > 0 && (
          <div className="mt-3 flex gap-3 overflow-x-auto pb-2">
            {message.results.map((movie) => (
              <MovieCard key={movie.id} movie={movie} />
            ))}
          </div>
        )}
      </div>
    </div>
  )
}

function UserBubble({ text }) {
  return (
    <div className="flex justify-end gap-3">
      <div className="max-w-lg rounded-2xl rounded-tr-sm bg-gradient-to-r from-[var(--color-blue-royal)] to-[var(--color-blue-azure)] px-4 py-3 text-sm text-white">
        {text}
      </div>
      <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-white/10 text-slate-300">
        <UserIcon size={16} />
      </div>
    </div>
  )
}

export default function Assistant() {
  const { user } = useAuth()
  const [input, setInput] = useState('')
  const [messages, setMessages] = useState([])
  const [isThinking, setIsThinking] = useState(false)
  const bottomRef = useRef(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, isThinking])

  async function send(text) {
    const trimmed = text.trim()
    if (!trimmed || isThinking) return

    setMessages((prev) => [...prev, { role: 'user', text: trimmed }])
    setInput('')
    setIsThinking(true)

    try {
      const answer = await assistantService.ask(trimmed)
      setMessages((prev) => [...prev, { role: 'assistant', ...answer }])
    } catch {
      setMessages((prev) => [
        ...prev,
        { role: 'assistant', reply: "Something went wrong reaching the assistant — try again in a moment.", results: [] },
      ])
    } finally {
      setIsThinking(false)
    }
  }

  function handleSubmit(e) {
    e.preventDefault()
    send(input)
  }

  return (
    <div className="mx-auto flex h-[calc(100vh-4rem)] max-w-4xl flex-col px-4 sm:px-6 lg:px-8">
      <div className="flex items-center gap-3 border-b border-white/5 py-6">
        <div className="flex h-11 w-11 items-center justify-center rounded-full bg-gradient-to-br from-[var(--color-gold)]/20 to-[var(--color-blue-royal)]/20 text-[var(--color-gold)]">
          <Sparkles size={20} />
        </div>
        <div>
          <h1 className="font-display text-xl font-semibold text-white">Movie Assistant</h1>
          <p className="text-xs text-slate-400">
            Ask in plain language — genre, mood, runtime, rating, or "something like ___"
          </p>
        </div>
      </div>

      <div className="flex-1 space-y-6 overflow-y-auto py-6">
        {messages.length === 0 && (
          <motion.div
            initial={{ opacity: 0, y: 8 }}
            animate={{ opacity: 1, y: 0 }}
            className="flex flex-col items-center justify-center gap-4 py-12 text-center"
          >
            <p className="text-sm text-slate-400">
              {user ? `Hi ${user.full_name.split(' ')[0]}, ` : ''}what are you in the mood for?
            </p>
            <div className="flex flex-wrap justify-center gap-2">
              {SUGGESTED_PROMPTS.map((prompt) => (
                <button
                  key={prompt}
                  type="button"
                  onClick={() => send(prompt)}
                  className="rounded-full border border-white/10 px-3.5 py-1.5 text-xs font-medium text-slate-300 transition hover:border-[var(--color-gold)]/40 hover:text-[var(--color-gold)]"
                >
                  {prompt}
                </button>
              ))}
            </div>
          </motion.div>
        )}

        {messages.map((msg, i) =>
          msg.role === 'user' ? (
            <UserBubble key={i} text={msg.text} />
          ) : (
            <AssistantBubble key={i} message={msg} />
          )
        )}

        {isThinking && (
          <div className="flex gap-3">
            <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-[var(--color-gold)]/10 text-[var(--color-gold)]">
              <Bot size={16} />
            </div>
            <div className="glass-panel flex items-center gap-1.5 rounded-2xl rounded-tl-sm px-4 py-3">
              {[0, 1, 2].map((i) => (
                <motion.span
                  key={i}
                  className="h-1.5 w-1.5 rounded-full bg-slate-400"
                  animate={{ opacity: [0.3, 1, 0.3] }}
                  transition={{ repeat: Infinity, duration: 1.1, delay: i * 0.15 }}
                />
              ))}
            </div>
          </div>
        )}

        <div ref={bottomRef} />
      </div>

      <form onSubmit={handleSubmit} className="glass-panel mb-6 flex items-center gap-2 rounded-full p-1.5">
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          type="text"
          placeholder="e.g. Suggest a comedy under 2 hours"
          className="w-full bg-transparent px-3 py-2 text-sm text-white placeholder:text-slate-500 focus:outline-none"
        />
        <button
          type="submit"
          disabled={isThinking || !input.trim()}
          aria-label="Send"
          className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-gradient-to-r from-[var(--color-blue-royal)] to-[var(--color-blue-azure)] text-white transition hover:brightness-110 disabled:cursor-not-allowed disabled:opacity-50"
        >
          <Send size={16} />
        </button>
      </form>
    </div>
  )
}
