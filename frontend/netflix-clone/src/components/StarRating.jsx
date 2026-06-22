import { useState } from 'react'

function StarRating({ movieId, onRated, currentRating = 0 }) {
  const [hoverValue, setHoverValue] = useState(0)
  const [rated, setRated] = useState(currentRating)
  const [submitting, setSubmitting] = useState(false)

  const handleClick = (e, value) => {
    e.preventDefault()
    e.stopPropagation()
    if (submitting) return

    setSubmitting(true)
    setRated(value)

    Promise.resolve(onRated(movieId, value)).finally(() => {
      setSubmitting(false)
    })
  }

  const displayValue = hoverValue || rated

  return (
    <div
      className="flex gap-1 px-2"
      onClick={(e) => e.stopPropagation()}
    >
      {[1, 2, 3, 4, 5].map((star) => (
        <span
          key={star}
          role="button"
          tabIndex={0}
          onMouseEnter={() => setHoverValue(star)}
          onMouseLeave={() => setHoverValue(0)}
          onMouseDown={(e) => handleClick(e, star)}
          className="text-lg leading-none cursor-pointer select-none"
          style={{
            color: displayValue >= star ? '#facc15' : '#71717a',
            opacity: submitting ? 0.6 : 1,
          }}
        >
          &#9733;
        </span>
      ))}
    </div>
  )
}

export default StarRating
