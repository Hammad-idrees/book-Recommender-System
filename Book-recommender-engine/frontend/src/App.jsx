import { useEffect, useMemo, useRef, useState } from 'react'
import { getPopular, getRecommendations, searchTitles } from './api'

function BookCard({ book, onClick, showScore = false }) {
  return (
    <button className="card" onClick={onClick} type="button">
      <div className="cardImage">
        {book.image ? <img src={book.image} alt={book.title} /> : <div className="imageFallback" />}
      </div>
      <div className="cardBody">
        <div className="cardTitle" title={book.title}>
          {book.title}
        </div>
        <div className="cardMeta">{book.author || 'Unknown author'}</div>
        {typeof book.avg_rating === 'number' && typeof book.num_ratings === 'number' ? (
          <div className="cardMeta">
            {book.avg_rating.toFixed(2)} avg · {book.num_ratings} ratings
          </div>
        ) : null}
        {showScore && typeof book.score === 'number' ? (
          <div className="cardMeta">Similarity: {book.score.toFixed(3)}</div>
        ) : null}
      </div>
    </button>
  )
}

function SkeletonCard() {
  return (
    <div className="card skeletonCard" aria-hidden="true">
      <div className="cardImage skeletonBlock" />
      <div className="cardBody">
        <div className="skeletonLine w80" />
        <div className="skeletonLine w55" />
        <div className="skeletonLine w65" />
      </div>
    </div>
  )
}

export default function App() {
  const [popular, setPopular] = useState([])
  const [popularError, setPopularError] = useState('')
  const [isPopularLoading, setIsPopularLoading] = useState(true)

  const [query, setQuery] = useState('')
  const [suggestions, setSuggestions] = useState([])
  const [suggestionsError, setSuggestionsError] = useState('')
  const [isSearching, setIsSearching] = useState(false)
  const [isSuggestOpen, setIsSuggestOpen] = useState(false)
  const [activeSuggestion, setActiveSuggestion] = useState(-1)

  const [selectedTitle, setSelectedTitle] = useState('')
  const [recs, setRecs] = useState([])
  const [recsError, setRecsError] = useState('')
  const [isRecommending, setIsRecommending] = useState(false)
  const [k, setK] = useState(5)
  const [showScores, setShowScores] = useState(false)

  const searchTimer = useRef(null)
  const blurTimer = useRef(null)

  useEffect(() => {
    let cancelled = false
    setIsPopularLoading(true)
    getPopular()
      .then((data) => {
        if (!cancelled) setPopular(Array.isArray(data) ? data : [])
      })
      .catch((e) => {
        if (!cancelled) setPopularError(String(e.message || e))
      })
      .finally(() => {
        if (!cancelled) setIsPopularLoading(false)
      })
    return () => {
      cancelled = true
    }
  }, [])

  const canSearch = useMemo(() => query.trim().length >= 2, [query])

  useEffect(() => {
    setSuggestionsError('')
    setActiveSuggestion(-1)
    if (!canSearch) {
      setSuggestions([])
      return
    }

    setIsSearching(true)
    if (searchTimer.current) clearTimeout(searchTimer.current)
    searchTimer.current = setTimeout(() => {
      searchTitles(query, 10)
        .then((data) => {
          const items = Array.isArray(data) ? data : []
          setSuggestions(items)
          if (items.length) setIsSuggestOpen(true)
        })
        .catch((e) => setSuggestionsError(String(e.message || e)))
        .finally(() => setIsSearching(false))
    }, 250)

    return () => {
      if (searchTimer.current) clearTimeout(searchTimer.current)
    }
  }, [query, canSearch])

  async function runRecommend(title) {
    const t = title?.trim()
    if (!t) return

    setSelectedTitle(t)
    setRecsError('')
    setIsRecommending(true)
    setRecs([])
    setIsSuggestOpen(false)
    setActiveSuggestion(-1)
    try {
      const data = await getRecommendations(t, k)
      setRecs(Array.isArray(data) ? data : [])
    } catch (e) {
      const msg = String(e?.message || e)
      setRecsError(msg)
      if (Array.isArray(e?.suggestions) && e.suggestions.length) {
        setSuggestions(e.suggestions.map((title) => ({ title })))
        setIsSuggestOpen(true)
      }
    } finally {
      setIsRecommending(false)
    }
  }

  function selectSuggestion(idx) {
    const s = suggestions[idx]
    if (!s?.title) return
    setQuery(s.title)
    setIsSuggestOpen(false)
    setSuggestions([])
    runRecommend(s.title)
  }

  function onSearchKeyDown(e) {
    if (!isSuggestOpen || suggestions.length === 0) {
      if (e.key === 'Enter') runRecommend(query)
      return
    }

    if (e.key === 'ArrowDown') {
      e.preventDefault()
      setActiveSuggestion((prev) => Math.min(prev + 1, suggestions.length - 1))
    } else if (e.key === 'ArrowUp') {
      e.preventDefault()
      setActiveSuggestion((prev) => Math.max(prev - 1, 0))
    } else if (e.key === 'Enter') {
      e.preventDefault()
      if (activeSuggestion >= 0) selectSuggestion(activeSuggestion)
      else runRecommend(query)
    } else if (e.key === 'Escape') {
      setIsSuggestOpen(false)
    }
  }

  return (
    <div className="page">
      <header className="header">
        <div className="headerTitle">Book Recommender</div>
        <div className="headerSub">Search a book title, then get similar recommendations.</div>
      </header>

      <section className="panel">
        <div className="panelTitle">Find a book</div>
        <div className="searchWrap">
          <div className="searchRow">
            <input
              className="searchInput"
              placeholder="Type at least 2 characters… (e.g. The Notebook)"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              onKeyDown={onSearchKeyDown}
              onFocus={() => {
                if (blurTimer.current) clearTimeout(blurTimer.current)
                if (suggestions.length) setIsSuggestOpen(true)
              }}
              onBlur={() => {
                // Allow click on suggestion before closing
                blurTimer.current = setTimeout(() => setIsSuggestOpen(false), 120)
              }}
            />
            {query.trim().length ? (
              <button
                className="iconBtn"
                type="button"
                title="Clear"
                onClick={() => {
                  setQuery('')
                  setSuggestions([])
                  setIsSuggestOpen(false)
                  setActiveSuggestion(-1)
                }}
              >
                ×
              </button>
            ) : null}
            <button className="primaryBtn" type="button" onClick={() => runRecommend(query)}>
              Recommend
            </button>
          </div>

          {isSuggestOpen && suggestions.length ? (
            <div className="suggestionsDropdown" role="listbox">
              {suggestions.map((s, idx) => (
                <button
                  key={`${s.title}-${idx}`}
                  className={`suggestionItem ${idx === activeSuggestion ? 'active' : ''}`}
                  type="button"
                  role="option"
                  aria-selected={idx === activeSuggestion}
                  onMouseDown={(e) => e.preventDefault()}
                  onClick={() => selectSuggestion(idx)}
                >
                  {s.title}
                </button>
              ))}
            </div>
          ) : null}
        </div>

        <div className="controlsRow">
          <div className="control">
            <div className="controlLabel">Top K</div>
            <input
              className="range"
              type="range"
              min="3"
              max="10"
              value={k}
              onChange={(e) => setK(Number(e.target.value))}
            />
            <div className="controlValue">{k}</div>
          </div>
          <label className="toggle">
            <input type="checkbox" checked={showScores} onChange={(e) => setShowScores(e.target.checked)} />
            <span className="toggleTrack" />
            <span className="toggleText">Show similarity score</span>
          </label>
        </div>

        <div className="hintRow">
          {isSearching ? <span>Searching…</span> : null}
          {suggestionsError ? <span className="errorText">{suggestionsError}</span> : null}
        </div>
      </section>

      <section className="panel">
        <div className="panelTitle">Recommendations {selectedTitle ? `for “${selectedTitle}”` : ''}</div>
        {isRecommending ? (
          <div className="grid">
            {Array.from({ length: Math.max(3, k) }).map((_, i) => (
              <SkeletonCard key={i} />
            ))}
          </div>
        ) : null}
        {recsError ? <div className="errorBox">{recsError}</div> : null}
        {!isRecommending && !recsError && recs.length === 0 ? (
          <div className="muted">Pick a book title above to see recommendations.</div>
        ) : null}
        {recs.length ? (
          <div className="grid">
            {recs.map((b) => (
              <BookCard key={b.title} book={b} showScore={showScores} onClick={() => runRecommend(b.title)} />
            ))}
          </div>
        ) : null}
      </section>

      <section className="panel">
        <div className="panelTitle">Popular books</div>
        {popularError ? <div className="errorBox">{popularError}</div> : null}
        {!popularError && isPopularLoading ? (
          <div className="grid">
            {Array.from({ length: 10 }).map((_, i) => (
              <SkeletonCard key={i} />
            ))}
          </div>
        ) : null}
        {!popularError && !isPopularLoading && popular.length === 0 ? <div className="muted">No popular books yet.</div> : null}
        {!isPopularLoading && popular.length ? (
          <div className="grid">
            {popular.map((b) => (
              <BookCard key={b.title} book={b} onClick={() => runRecommend(b.title)} />
            ))}
          </div>
        ) : null}
      </section>

      <footer className="footer">
        Backend: FastAPI · Model: cosine similarity collaborative filtering
      </footer>
    </div>
  )
}

