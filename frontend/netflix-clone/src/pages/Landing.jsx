import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { getTrendingMovies } from '../api/client'
import Footer from '../components/Footer'

const FAQS = [
  {
    q: 'What is Netfllix?',
    a: 'Netfllix is a demo movie recommender system built on the real Netflix Prize dataset, using Matrix Factorization to generate personalized recommendations.',
  },
  {
    q: 'Do I need to pay anything?',
    a: 'No. This is a student project demo — completely free to explore.',
  },
  {
    q: 'How does it recommend movies for me?',
    a: 'A Funk-SVD matrix factorization model, trained on 99 million real ratings, learns hidden taste patterns and predicts what you would rate each movie.',
  },
  {
    q: 'Can I try it without any rating history?',
    a: 'Yes. You can start fresh and rate a few movies, or borrow a sample viewing history to see instant personalized results.',
  },
]

function Landing() {
  const [trending, setTrending] = useState([])
  const [openFaq, setOpenFaq] = useState(null)
  const navigate = useNavigate()

  useEffect(() => {
    getTrendingMovies(10)
      .then((res) => setTrending(res.data.movies))
      .catch(() => {})
  }, [])

  return (
    <div className="min-h-screen bg-black">
      <nav className="flex items-center justify-between px-4 md:px-12 py-5 border-b border-zinc-900">
        <h1 className="text-red-600 text-2xl font-bold tracking-tight">Netfllix</h1>
        <button
          onClick={() => navigate('/login')}
          className="bg-red-600 hover:bg-red-700 text-white text-sm font-semibold px-4 py-2 rounded transition"
        >
          Sign In
        </button>
      </nav>

      <section
        className="relative px-4 md:px-12 py-24 md:py-36 text-center"
        style={{
          backgroundImage:
            'linear-gradient(rgba(0,0,0,0.6), rgba(0,0,0,0.8)), url(https://image.tmdb.org/t/p/w1280/6oom5QYQ2yQTMJIbnvbkBL9cHo6.jpg)',
          backgroundSize: 'cover',
          backgroundPosition: 'center 20%',
        }}
      >
        <h2 className="text-white text-3xl md:text-5xl font-bold mb-4">
          Recommendations, reimagined.
        </h2>
        <p className="text-zinc-300 text-lg md:text-xl mb-6 max-w-2xl mx-auto">
          A real movie recommender, powered by Matrix Factorization trained on
          99 million ratings. No subscription. Just sign up and explore.
        </p>
        <button
          onClick={() => navigate('/register')}
          className="bg-red-600 hover:bg-red-700 text-white text-lg font-semibold px-8 py-4 rounded transition"
        >
          Get Started &rarr;
        </button>
      </section>

      {trending.length > 0 && (
        <section className="px-4 md:px-12 py-12 border-t border-zinc-900">
          <h3 className="text-white text-2xl font-semibold mb-6">Trending Now</h3>
          <div className="flex gap-3 overflow-x-auto pb-4 scrollbar-hide">
            {trending.map((movie) => (
              <div key={movie.movie_id} className="flex-shrink-0 w-36 md:w-44">
                {movie.poster_url ? (
                  <img
                    src={movie.poster_url}
                    alt={movie.title}
                    className="w-full h-52 md:h-64 object-cover rounded-md"
                    loading="lazy"
                  />
                ) : (
                  <div className="w-full h-52 md:h-64 bg-zinc-800 rounded-md flex items-center justify-center p-3 text-center">
                    <span className="text-zinc-400 text-xs">{movie.title}</span>
                  </div>
                )}
                <p className="text-white text-sm mt-2 truncate">{movie.title}</p>
              </div>
            ))}
          </div>
        </section>
      )}

      <section className="px-4 md:px-12 py-16 border-t border-zinc-900">
        <h3 className="text-white text-2xl md:text-3xl font-bold text-center mb-12">
          How It Works
        </h3>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-8 max-w-5xl mx-auto">
          <div className="text-center">
            <div className="text-4xl mb-3">🧠</div>
            <h4 className="text-white font-semibold mb-2">Real Matrix Factorization</h4>
            <p className="text-zinc-400 text-sm">
              A Funk-SVD model trained on 99M real movie ratings, RMSE 0.92.
            </p>
          </div>
          <div className="text-center">
            <div className="text-4xl mb-3">🎬</div>
            <h4 className="text-white font-semibold mb-2">Real Dataset</h4>
            <p className="text-zinc-400 text-sm">
              Built on the actual Netflix Prize dataset — 17,770 movies, 480K users.
            </p>
          </div>
          <div className="text-center">
            <div className="text-4xl mb-3">⚡</div>
            <h4 className="text-white font-semibold mb-2">Instant Personalization</h4>
            <p className="text-zinc-400 text-sm">
              Borrow a sample viewing history and see recommendations immediately.
            </p>
          </div>
          <div className="text-center">
            <div className="text-4xl mb-3">⭐</div>
            <h4 className="text-white font-semibold mb-2">Rate As You Go</h4>
            <p className="text-zinc-400 text-sm">
              Start fresh and rate movies to build your own taste profile live.
            </p>
          </div>
        </div>
      </section>

      <section className="px-4 md:px-12 py-16 border-t border-zinc-900 max-w-3xl mx-auto">
        <h3 className="text-white text-2xl md:text-3xl font-bold text-center mb-10">
          Frequently Asked Questions
        </h3>
        <div className="space-y-2">
          {FAQS.map((item, i) => (
            <div key={i} className="border-b border-zinc-800">
              <button
                onClick={() => setOpenFaq(openFaq === i ? null : i)}
                className="w-full flex items-center justify-between py-4 text-left text-white text-base md:text-lg font-medium"
              >
                {item.q}
                <span className="text-zinc-400">{openFaq === i ? '−' : '+'}</span>
              </button>
              {openFaq === i && (
                <p className="text-zinc-400 text-sm pb-4">{item.a}</p>
              )}
            </div>
          ))}
        </div>
      </section>

      <section className="px-4 py-16 border-t border-zinc-900 text-center">
        <h3 className="text-white text-2xl md:text-3xl font-bold mb-6">
          Ready to explore?
        </h3>
        <button
          onClick={() => navigate('/register')}
          className="bg-red-600 hover:bg-red-700 text-white text-lg font-semibold px-8 py-4 rounded transition"
        >
          Get Started &rarr;
        </button>
      </section>

      <Footer />
    </div>
  )
}

export default Landing
