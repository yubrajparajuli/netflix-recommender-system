import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { getSampleProfiles } from '../api/client'
import { useAuth } from '../context/AuthContext'
import ProfileCard from '../components/ProfileCard'

function ExploreProfile() {
  const [profiles, setProfiles] = useState([])
  const [selectedCustomerId, setSelectedCustomerId] = useState(null)
  const [loading, setLoading] = useState(true)

  const navigate = useNavigate()
  const { user, loginUser } = useAuth()

  useEffect(() => {
    loadProfiles()
  }, [])

  const loadProfiles = async () => {
    setLoading(true)
    try {
      const res = await getSampleProfiles(6)
      setProfiles(res.data)
    } catch (err) {
      console.error('Failed to load profiles', err)
    } finally {
      setLoading(false)
    }
  }

  const handleConfirm = () => {
    if (!selectedCustomerId) return

    loginUser({
      access_token: localStorage.getItem('access_token'),
      username: user.username,
      customer_id: selectedCustomerId,
      is_new_user: false,
    })

    navigate('/app')
  }

  return (
    <div className="min-h-screen bg-black px-4 py-12">
      <div className="max-w-3xl mx-auto">
        <button
          onClick={() => navigate('/welcome')}
          className="text-zinc-500 text-sm mb-6 hover:text-zinc-300 transition"
        >
          &larr; Back
        </button>

        <h1 className="text-white text-2xl md:text-3xl font-bold mb-2">
          Borrow a Viewing History
        </h1>
        <p className="text-zinc-400 text-sm mb-8">
          Pick a profile to instantly see personalized recommendations powered by real rating history.
        </p>

        {loading ? (
          <p className="text-zinc-500 text-sm">Loading profiles...</p>
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 mb-8">
            {profiles.map((profile) => (
              <ProfileCard
                key={profile.customer_id}
                profile={profile}
                selected={selectedCustomerId === profile.customer_id}
                onSelect={setSelectedCustomerId}
              />
            ))}
          </div>
        )}

        <button
          onClick={handleConfirm}
          disabled={!selectedCustomerId}
          className="w-full sm:w-auto bg-red-600 hover:bg-red-700 disabled:bg-zinc-800 disabled:text-zinc-500 disabled:cursor-not-allowed text-white font-semibold px-8 py-3 rounded transition"
        >
          Continue with this profile
        </button>
      </div>
    </div>
  )
}

export default ExploreProfile
