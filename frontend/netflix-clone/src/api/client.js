import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

const client = axios.create({
  baseURL: API_BASE_URL,
})

client.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

export const register = (data) => client.post('/auth/register', data)
export const login = (data) => client.post('/auth/login', data)

export const getTrendingMovies = (limit = 20) =>
  client.get(`/movies/trending?limit=${limit}`)

export const getTopRatedMovies = (limit = 20) =>
  client.get(`/movies/top-rated?limit=${limit}`)

export const getRecentMovies = (limit = 20) =>
  client.get(`/movies/recent?limit=${limit}`)

export const getHiddenGems = (limit = 20) =>
  client.get(`/movies/hidden-gems?limit=${limit}`)

export const searchMovies = (query, limit = 20) =>
  client.get(`/movies/search?q=${encodeURIComponent(query)}&limit=${limit}`)

export const getRecommendations = (customerId, n = 10) =>
  client.get(`/recommendations/${customerId}?n=${n}`)

export const getSampleProfiles = (limit = 6) =>
  client.get(`/profiles/samples?limit=${limit}`)

export const submitRating = (movieId, rating) =>
  client.post('/ratings', { movie_id: movieId, rating })

export const getMyRatings = () => client.get('/ratings/me')

export default client
