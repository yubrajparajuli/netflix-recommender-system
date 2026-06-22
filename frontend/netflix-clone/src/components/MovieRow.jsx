import MovieCard from './MovieCard'

function MovieRow({ title, movies, onRate }) {
  if (!movies || movies.length === 0) return null

  return (
    <div className="mb-8">
      <h2 className="text-white text-xl md:text-2xl font-semibold mb-3 px-4 md:px-8">
        {title}
      </h2>
      <div className="flex gap-3 overflow-x-auto px-4 md:px-8 pb-4 scrollbar-hide">
        {movies.map((movie) => (
          <MovieCard key={movie.movie_id} movie={movie} onRate={onRate} />
        ))}
      </div>
    </div>
  )
}

export default MovieRow
