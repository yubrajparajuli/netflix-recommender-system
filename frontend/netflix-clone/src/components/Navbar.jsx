import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'

function Navbar({ onSearch }) {
  const [query, setQuery] = useState('')
  const { user, logoutUser } = useAuth()
  const navigate = useNavigate()

  const handleSearchSubmit = (e) => {
    e.preventDefault()
    onSearch(query)
  }

  const handleLogout = () => {
  navigate('/landing')
  setTimeout(() => logoutUser(), 0)
}

  return (
    <nav className="fixed top-0 left-0 right-0 z-50 bg-gradient-to-b from-black/90 to-transparent px-4 md:px-8 py-4 flex items-center justify-between">
      <h1 className="text-red-600 text-2xl font-bold tracking-tight">Netfllix</h1>

      <form onSubmit={handleSearchSubmit} className="hidden md:block flex-1 max-w-xs mx-6">
        <input
          type="text"
          placeholder="Search movies..."
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          className="w-full bg-black/60 border border-zinc-700 text-white text-sm px-4 py-2 rounded outline-none focus:ring-2 focus:ring-red-600"
        />
      </form>

      <div className="flex items-center gap-4">
        <span className="text-white text-sm hidden sm:inline">
          Hi, {user?.username}
          {user?.isNewUser && <span className="text-zinc-400 ml-1">(new)</span>}
        </span>
        <button
          onClick={handleLogout}
          className="text-white text-sm border border-zinc-600 px-3 py-1.5 rounded hover:bg-white/10 transition"
        >
          Logout
        </button>
      </div>
    </nav>
  )
}

export default Navbar