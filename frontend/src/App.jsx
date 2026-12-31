import { useState } from 'react'

function App() {
  const [query, setQuery] = useState('')
  const [recommendations, setRecommendations] = useState([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const suggestions = [
    'Exploration and mystery',
    'Cozy and relaxing',
    'Survival and crafting',
    'Story-rich adventures',
  ]

  async function handleSearch(event) {
    event.preventDefault()

    if (!query.trim()) return

    setLoading(true)
    setError('')
    setRecommendations([])

    try {
      const response = await fetch('http://127.0.0.1:8000/recommend', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          query: query.trim(),
          top_n: 3,
        }),
      })

      if (!response.ok) {
        throw new Error('Something went wrong while finding games.')
      }

      const data = await response.json()
      setRecommendations(data.recommendations)
    } catch (err) {
      setError(err.message || 'Could not connect to Luvra. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  function selectSuggestion(suggestion) {
    setQuery(suggestion)
    setError('')
  }

  const categories = [
    {
      title: 'Lost in another world',
      description: 'Open worlds, exploration and discovery.',
      icon: '?',
    },
    {
      title: 'A little bit of survival',
      description: 'Gather, craft, build and make it through.',
      icon: '?',
    },
    {
      title: 'Slow down and unwind',
      description: 'Cozy worlds and peaceful experiences.',
      icon: '?',
    },
    {
      title: 'Give me a good story',
      description: 'Immersive worlds and memorable characters.',
      icon: '?',
    },
  ]

  return (
    <div className="min-h-screen bg-[#09090f] text-white">
      <nav className="flex items-center justify-between border-b border-white/10 px-6 py-5 md:px-16">
        <a href="/" className="text-2xl font-bold tracking-tight">
          luvra<span className="text-violet-400">.</span>
        </a>

        <div className="hidden items-center gap-8 text-sm text-gray-400 md:flex">
          <a href="#discover" className="transition hover:text-white">Discover</a>
          <a href="#how-it-works" className="transition hover:text-white">How it works</a>
        </div>

        <span className="rounded-full border border-violet-400/30 px-4 py-2 text-xs text-violet-300">
          AI-powered discovery
        </span>
      </nav>

      <main>
        <section className="relative overflow-hidden px-6 pb-24 pt-24 text-center md:px-16 md:pt-32">
          <div className="pointer-events-none absolute left-1/2 top-20 -z-0 h-72 w-72 -translate-x-1/2 rounded-full bg-violet-600/20 blur-[120px]" />

          <div className="relative mx-auto max-w-4xl">
            <span className="mb-8 inline-block rounded-full border border-violet-400/20 bg-violet-400/10 px-4 py-2 text-xs tracking-wide text-violet-300">
              YOUR NEXT FAVOURITE GAME STARTS HERE
            </span>

            <h1 className="text-5xl font-semibold leading-tight tracking-tight md:text-7xl">
              Find games by
              <br />
              mixing what you <span className="text-violet-400">love.</span>
            </h1>

            <p className="mx-auto mt-7 max-w-2xl text-base leading-7 text-gray-400 md:text-lg">
              Forget endless scrolling. Tell Luvra what you're in the mood
              for, mix your favourite mechanics and discover games that
              match your taste.
            </p>

            <form
              onSubmit={handleSearch}
              className="mx-auto mt-12 flex max-w-2xl flex-col gap-3 rounded-2xl border border-white/10 bg-white/[0.04] p-3 shadow-2xl shadow-violet-950/20 sm:flex-row"
            >
              <input
                type="text"
                value={query}
                onChange={(event) => setQuery(event.target.value)}
                placeholder="Describe the game you're looking for..."
                className="min-w-0 flex-1 bg-transparent px-4 py-3 text-sm text-white outline-none placeholder:text-gray-500"
              />

              <button
                type="submit"
                disabled={loading || !query.trim()}
                className="rounded-xl bg-violet-500 px-7 py-3 text-sm font-semibold transition hover:bg-violet-400 disabled:cursor-not-allowed disabled:opacity-50"
              >
                {loading ? 'Finding games...' : 'Discover games ?'}
              </button>
            </form>

            {error && (
              <p className="mt-5 text-sm text-red-400">{error}</p>
            )}

            <div className="mt-7 flex flex-wrap items-center justify-center gap-2">
              <span className="mr-1 text-xs text-gray-500">Try:</span>

              {suggestions.map((suggestion) => (
                <button
                  key={suggestion}
                  onClick={() => selectSuggestion(suggestion)}
                  className="rounded-full border border-white/10 px-3 py-2 text-xs text-gray-400 transition hover:border-violet-400/50 hover:text-violet-300"
                >
                  {suggestion}
                </button>
              ))}
            </div>
          </div>
        </section>

        {recommendations.length > 0 && (
          <section className="mx-auto max-w-6xl px-6 pb-24 md:px-16">
            <p className="mb-2 text-xs font-semibold uppercase tracking-[0.2em] text-violet-400">
              Your discoveries
            </p>

            <h2 className="mb-8 text-2xl font-semibold md:text-3xl">
              Games that match your taste
            </h2>

            <div className="grid gap-5 md:grid-cols-2 lg:grid-cols-3">
              {recommendations.map((game) => (
                <article
                  key={game.id}
                  className="rounded-2xl border border-white/10 bg-white/[0.03] p-6 transition hover:border-violet-400/40"
                >
                  <img
                    src={`/game-covers/${game.title.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '')}.jpg`}
                    alt={`${game.title} cover`}
                    className="mb-5 h-64 w-full rounded-xl object-contain bg-black/20"
                    onError={(event) => {
                      event.currentTarget.style.display = 'none'
                    }}
                  />

                  <div className="mb-4 flex flex-wrap gap-2">
                    {game.genres.map((genre) => (
                      <span
                        key={genre}
                        className="rounded-full bg-violet-500/10 px-3 py-1 text-xs text-violet-300"
                      >
                        {genre}
                      </span>
                    ))}
                  </div>

                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <h3 className="text-xl font-semibold">{game.title}</h3>
                    {game.release_year && (
                      <span className="rounded-full border border-white/10 px-3 py-1 text-xs text-gray-400">
                        {game.release_year}
                      </span>
                    )}
                  </div>

                  <p className="mt-3 text-sm leading-6 text-gray-400">
                    {game.description}
                  </p>

                  <div className="mt-5 border-t border-white/10 pt-4">
                    <p className="mb-2 text-xs font-semibold uppercase tracking-wider text-gray-500">
                      Platforms
                    </p>
                    <div className="flex flex-wrap gap-2">
                      {(game.platforms || []).map((platform) => (
                        <span
                          key={platform}
                          className="rounded-lg bg-white/[0.06] px-2.5 py-1 text-xs text-gray-300"
                        >
                          {platform}
                        </span>
                      ))}
                    </div>
                  </div>

                  <div className="mt-4">
                    <p className="mb-2 text-xs font-semibold uppercase tracking-wider text-gray-500">
                      Gameplay mechanics
                    </p>
                    <div className="flex flex-wrap gap-2">
                      {(game.mechanics || []).map((mechanic) => (
                        <span
                          key={mechanic}
                          className="rounded-lg border border-violet-400/20 bg-violet-500/[0.06] px-2.5 py-1 text-xs text-violet-200"
                        >
                          {mechanic}
                        </span>
                      ))}
                    </div>
                  </div>

                  <div className="mt-5 flex items-center justify-between border-t border-white/10 pt-4">
                    <p className="text-xs text-gray-500">
                      Match similarity: {game.similarity_score}
                    </p>

                    {game.store_url && (
                      <a
                        href={game.store_url}
                        target="_blank"
                        rel="noreferrer"
                        className="text-xs font-medium text-violet-300 transition hover:text-violet-200"
                      >
                        View on Steam ↗
                      </a>
                    )}
                  </div>
                </article>
              ))}
            </div>
          </section>
        )}

        <section id="discover" className="mx-auto max-w-6xl px-6 pb-24 md:px-16">
          <div className="mb-8">
            <p className="mb-2 text-xs font-semibold uppercase tracking-[0.2em] text-violet-400">
              Explore your taste
            </p>
            <h2 className="text-2xl font-semibold md:text-3xl">
              What are you in the mood for?
            </h2>
            <p className="mt-3 text-sm text-gray-500">
              Start with a feeling, a mechanic or a world you want to explore.
            </p>
          </div>

          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            {categories.map((item) => (
              <button
                key={item.title}
                onClick={() => {
                  selectSuggestion(item.description)
                  window.scrollTo({ top: 0, behavior: 'smooth' })
                }}
                className="group rounded-2xl border border-white/10 bg-white/[0.03] p-6 text-left transition hover:-translate-y-1 hover:border-violet-400/40 hover:bg-violet-500/[0.06]"
              >
                <span className="mb-6 block text-2xl text-violet-400">
                  {item.icon}
                </span>
                <h3 className="font-medium text-white">{item.title}</h3>
                <p className="mt-2 text-sm leading-6 text-gray-500">
                  {item.description}
                </p>
              </button>
            ))}
          </div>
        </section>

        <section id="how-it-works" className="border-t border-white/10 px-6 py-16 text-center">
          <h2 className="text-2xl font-semibold">Discovery should feel personal.</h2>
          <p className="mx-auto mt-4 max-w-xl text-sm leading-6 text-gray-500">
            Mix genres, mechanics, moods and experiences. Luvra helps you
            find games beyond the usual recommendations.
          </p>
        </section>
      </main>

      <footer className="border-t border-white/10 px-6 py-6 text-center text-xs text-gray-600">
        © 2026 Luvra. Find games by mixing what you love.
      </footer>
    </div>
  )
}

export default App
