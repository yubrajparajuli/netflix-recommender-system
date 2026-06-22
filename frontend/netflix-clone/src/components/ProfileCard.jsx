import { useState } from 'react'

function ProfileCard({ profile, selected, onSelect }) {
  const [hovered, setHovered] = useState(false)
  const [pressed, setPressed] = useState(false)

  const isActive = selected || hovered

  return (
    <div
      onClick={() => onSelect(profile.customer_id)}
      onMouseEnter={() => setHovered(true)}
      onMouseLeave={() => { setHovered(false); setPressed(false) }}
      onMouseDown={() => setPressed(true)}
      onMouseUp={() => setPressed(false)}
      style={{
        border: isActive ? '2px solid #dc2626' : '2px solid #3f3f46',
        backgroundColor: selected
          ? 'rgba(127, 29, 29, 0.35)'
          : hovered
          ? '#27272a'
          : '#18181b',
        transform: pressed
          ? 'scale(0.98) translateY(0px)'
          : hovered
          ? 'translateY(-2px) scale(1)'
          : 'translateY(0) scale(1)',
        boxShadow: hovered ? '0 8px 20px rgba(0,0,0,0.4)' : 'none',
        transition: 'all 0.15s ease',
      }}
      className="cursor-pointer text-left p-4 rounded-lg"
    >
      <div className="flex items-center justify-between mb-2">
        <span className="text-white font-semibold text-sm">{profile.label}</span>
        {selected && (
          <span className="flex items-center gap-1 bg-red-600 text-white text-[10px] font-bold px-2 py-0.5 rounded">
            ✓ SELECTED
          </span>
        )}
      </div>
      <p className="text-zinc-400 text-xs mb-2">
        {profile.rating_count.toLocaleString()} ratings
      </p>
      <p className="text-zinc-500 text-xs mb-1">Loves:</p>
      <p className="text-zinc-300 text-xs leading-relaxed">
        {profile.top_movies.join(", ")}
      </p>
    </div>
  )
}

export default ProfileCard
