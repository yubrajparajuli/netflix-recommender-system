import { useState, useEffect } from 'react'
import Navbar from '../components/Navbar'
import MovieRow from '../components/MovieRow'
import Footer from '../components/Footer'
import {
  getTrendingMovies,
  getTopRatedMovies,
  getRecentMovies,
  getHiddenGems,
  searchMovies,
  getRecommendations,
  submitRating,
  getMyRatings,
} from '../api/client'
import { useAuth } from '../context/AuthContext'

const BATCH_SIZE = 5

function Home() {
  const { user } = useAuth()
  const [recommendations, setRecommendations] = useState([])
  const [trending, setTrending] = useState([])
  const [topRated, setTopRated] = useState([])
  const [recent, setRecent] = useState([])
  const [hiddenGems, setHiddenGems] = useState([])
  const [searchResults, setSearchResults] = useState([])
  const [searchQuery, setSearchQuery] = useState('')
  const [loading, setLoading] = useState(true)
  const [myRatingsCount, setMyRatingsCount] = useState(0)
  const [refreshing, setRefreshing] = useState(false)
  const [justRefreshed, setJustRefreshed] = useState(false)

  const isDatasetUser = user?.customerId !== null && user?.customerId !== undefined

  useEffect(() => {
    loadAll()
  }, [user])

  const loadAll = async () => {
    setLoading(true)
    try {
      const [trendingRes, topRatedRes, recentRes, gemsRes] = await Promise.all([
        getTrendingMovies(20),
        getTopRatedMovies(20),
        getRecentMovies(20),
        getHiddenGems(20),
      ])

      setTrending(trendingRes.data.movies)
      setTopRated(topRatedRes.data.movies)
      setRecent(recentRes.data.movies)
      setHiddenGems(gemsRes.data.movies)

      if (isDatasetUser) {
        const recRes = await getRecommendations(user.customerId, 20)
        setRecommendations(recRes.data.recommendations)
      } else {
        const myRatings = await getMyRatings()
        setMyRatingsCount(myRatings.data.length)

        if (myRatings.data.length >= BATCH_SIZE) {
          const recRes = await getRecommendations(999999999, 20)
          setRecommendations(recRes.data.recommendations)
        }
      }
    } catch (err) {
      console.error('Failed to load movies', err)
    } finally {
      setLoading(false)
    }
  }

  const handleRate = async (movieId, rating) => {
    await submitRating(movieId, rating)
    const newCount = myRatingsCount + 1
    setMyRatingsCount(newCount)

    if (newCount % BATCH_SIZE === 0) {
      setRefreshing(true)
      try {
        const recRes = await getRecommendations(999999999, 20)
        setRecommendations(recRes.data.recommendations)
        setJustRefreshed(true)
        setTimeout(() => setJustRefreshed(false), 4000)
      } finally {
        setRefreshing(false)
      }
    }
  }

  const handleSearch = async (query) => {
    setSearchQuery(query)
    if (!query.trim()) {
      setSearchResults([])
      return
    }
    try {
      const res = await searchMovies(query, 20)
      setSearchResults(res.data.movies)
    } catch (err) {
      console.error('Search failed', err)
    }
  }

  const heroMovie = recommendations[0] || trending[0]
  const canRate = !isDatasetUser
  const ratingsUntilNextRefresh = BATCH_SIZE - (myRatingsCount % BATCH_SIZE)
  const remainingDisplay = ratingsUntilNextRefresh === BATCH_SIZE ? 0 : ratingsUntilNextRefresh

  return (
    <div className="min-h-screen bg-black">
      <Navbar onSearch={handleSearch} />

      {heroMovie && (
        <div className="relative h-[60vh] md:h-[75vh] w-full">
          {heroMovie.poster_url && (
            <img
              src={heroMovie.poster_url}
              alt={heroMovie.title}
              className="w-full h-full object-cover object-top opacity-40"
            />
          )}
          <div className="absolute inset-0 bg-gradient-to-t from-black via-black/40 to-transparent" />
          <div className="absolute bottom-28 left-4 md:left-8 max-w-lg">
            <h1 className="text-white text-3xl md:text-5xl font-bold mb-3">
              {heroMovie.title}
            </h1>
            {heroMovie.year && (
              <p className="text-zinc-300 text-lg">{heroMovie.year}</p>
            )}
          </div>
        </div>
      )}

      <div className="relative -mt-8 z-10 pb-10">
        {canRate && (
          <div className="mx-4 md:mx-8 mb-6 bg-zinc-900 border border-zinc-800 rounded-lg p-5 flex items-center justify-between flex-wrap gap-3">
            <div>
              <p className="text-white text-sm font-semibold mb-1">
                Build Your Taste Profile
              </p>
              <p className="text-zinc-400 text-sm">
                {refreshing
                  ? 'Updating your recommendations...'
                  : myRatingsCount === 0
                  ? `Rate ${BATCH_SIZE} movies to unlock your personalized recommendations.`
                  : `${myRatingsCount} rated so far. Rate ${remainingDisplay === 0 ? BATCH_SIZE : BATCH_SIZE - remainingDisplay} more to refresh your picks.`}
              </p>
            </div>
            <div className="flex items-center gap-1.5">
              {Array.from({ length: BATCH_SIZE }).map((_, i) => (
                <span
                  key={i}
                  className="w-2 h-2 rounded-full"
                  style={{
                    backgroundColor:
                      i < (myRatingsCount % BATCH_SIZE || (myRatingsCount > 0 ? BATCH_SIZE : 0))
                        ? '#dc2626'
                        : '#3f3f46',
                  }}
                />
              ))}
              <span className="text-zinc-500 text-xs ml-1">
                {myRatingsCount % BATCH_SIZE}/{BATCH_SIZE}
              </span>
            </div>
          </div>
        )}

        {justRefreshed && (
          <div className="mx-4 md:mx-8 mb-6 bg-zinc-900 border border-red-900 rounded-lg p-5">
            <p className="text-white text-sm font-semibold mb-1">
              Your Recommendations Were Updated
            </p>
            <p className="text-zinc-400 text-sm">
              Based on everything you've rated so far, here's what's new for you.
            </p>
          </div>
        )}

        {loading ? (
          <p className="text-white text-center py-20">Loading movies...</p>
        ) : (
          <>
            {searchQuery && (
              <MovieRow
                title={`Search results for "${searchQuery}"`}
                movies={searchResults}
                onRate={canRate ? handleRate : null}
              />
            )}

            {!searchQuery && (
              <>
                {recommendations.length > 0 && (
                  <MovieRow
                    title="Recommended for You"
                    movies={recommendations}
                    onRate={canRate ? handleRate : null}
                  />
                )}
                <MovieRow
                  title={isDatasetUser ? 'Popular on Netflix' : 'Trending Now'}
                  movies={trending}
                  onRate={canRate ? handleRate : null}
                />
                <MovieRow title="Top Rated Movies" movies={topRated} onRate={canRate ? handleRate : null} />
                <MovieRow title="Recently Added" movies={recent} onRate={canRate ? handleRate : null} />
                <MovieRow title="Hidden Gems" movies={hiddenGems} onRate={canRate ? handleRate : null} />
              </>
            )}
          </>
        )}
      </div>

      <Footer />
    </div>
  )
}

export default Home
