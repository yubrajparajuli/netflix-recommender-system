import StarRating from './StarRating'

function MovieCard({ movie, onRate }) {
  return (
    <div className="flex-shrink-0 w-40 md:w-48 group">
      <div className="relative overflow-hidden rounded-md transition-transform duration-300 group-hover:scale-105">
        {movie.poster_url ? (
          <img
            src={movie.poster_url}
            alt={movie.title}
            className="w-full h-60 md:h-72 object-cover"
            loading="lazy"
          />
        ) : (
          <div className="w-full h-60 md:h-72 bg-zinc-800 flex items-center justify-center p-3 text-center">
            <span className="text-zinc-400 text-sm">{movie.title}</span>
          </div>
        )}

        {movie.predicted_rating && (
          <div className="absolute top-2 right-2 bg-black/70 text-green-400 text-xs font-bold px-2 py-1 rounded">
            {Math.round((movie.predicted_rating / 5) * 100)}% match
          </div>
        )}

        {onRate && (
          <div className="absolute bottom-0 left-0 right-0 bg-black/80 py-2 flex justify-center opacity-0 group-hover:opacity-100 transition-opacity">
            <StarRating movieId={movie.movie_id} onRated={onRate} />
          </div>
        )}
      </div>
      <p className="text-white text-sm mt-2 truncate">{movie.title}</p>
      {movie.year && <p className="text-zinc-500 text-xs">{movie.year}</p>}
    </div>
  )
}

export default MovieCard
