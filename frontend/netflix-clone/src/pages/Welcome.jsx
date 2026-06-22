import { useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'

function Welcome() {
  const navigate = useNavigate()
  const { user, loginUser } = useAuth()

  const handleBeginJourney = () => {
    loginUser({
      access_token: localStorage.getItem('access_token'),
      username: user.username,
      customer_id: null,
      is_new_user: true,
    })
    navigate('/app')
  }

  return (
    <div className="min-h-screen bg-black flex items-center justify-center px-4">
      <div className="max-w-3xl w-full text-center">
        <p className="text-zinc-500 text-sm mb-2">Welcome, {user?.username}</p>
        <h1 className="text-white text-3xl md:text-4xl font-bold mb-12">
          How would you like to begin?
        </h1>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-6">
          <div
            onClick={handleBeginJourney}
            className="group cursor-pointer bg-zinc-900 hover:bg-zinc-800 border border-zinc-800 hover:border-red-600 rounded-lg p-8 text-left transition-all duration-200"
          >
            <div className="w-12 h-12 rounded-full bg-red-600/20 flex items-center justify-center mb-5 group-hover:bg-red-600/30 transition-colors">
              <span className="text-red-500 text-2xl">✦</span>
            </div>
            <h2 className="text-white text-xl font-semibold mb-2">
              Begin Your Journey
            </h2>
            <p className="text-zinc-400 text-sm leading-relaxed mb-5">
              Start fresh and build your own taste profile by rating a few movies.
            </p>
            <span className="text-red-500 text-sm font-medium flex items-center gap-1.5 group-hover:gap-2.5 transition-all">
              Get started <span aria-hidden="true">&rarr;</span>
            </span>
          </div>

          <div
            onClick={() => navigate('/explore-profile')}
            className="group cursor-pointer bg-zinc-900 hover:bg-zinc-800 border border-zinc-800 hover:border-red-600 rounded-lg p-8 text-left transition-all duration-200"
          >
            <div className="w-12 h-12 rounded-full bg-zinc-800 flex items-center justify-center mb-5 group-hover:bg-zinc-700 transition-colors">
              <span className="text-zinc-300 text-2xl">◎</span>
            </div>
            <h2 className="text-white text-xl font-semibold mb-2">
              Borrow a Viewing History
            </h2>
            <p className="text-zinc-400 text-sm leading-relaxed mb-5">
              Instantly explore personalized recommendations using a real sample profile.
            </p>
            <span className="text-zinc-300 text-sm font-medium flex items-center gap-1.5 group-hover:gap-2.5 transition-all">
              Browse profiles <span aria-hidden="true">&rarr;</span>
            </span>
          </div>
        </div>
      </div>
    </div>
  )
}

export default Welcome
