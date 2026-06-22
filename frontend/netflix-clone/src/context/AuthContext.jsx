import { createContext, useContext, useState, useEffect } from 'react'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const token = localStorage.getItem('access_token')
    const username = localStorage.getItem('username')
    const customerId = localStorage.getItem('customer_id')
    const isNewUser = localStorage.getItem('is_new_user')

    if (token && username) {
      setUser({
        username,
        customerId: customerId === 'null' ? null : Number(customerId),
        isNewUser: isNewUser === 'true',
      })
    }
    setLoading(false)
  }, [])

  const loginUser = (data) => {
    localStorage.setItem('access_token', data.access_token)
    localStorage.setItem('username', data.username)
    localStorage.setItem('customer_id', data.customer_id)
    localStorage.setItem('is_new_user', data.is_new_user)

    setUser({
      username: data.username,
      customerId: data.customer_id,
      isNewUser: data.is_new_user,
    })
  }

  const logoutUser = () => {
    localStorage.removeItem('access_token')
    localStorage.removeItem('username')
    localStorage.removeItem('customer_id')
    localStorage.removeItem('is_new_user')
    setUser(null)
  }

  return (
    <AuthContext.Provider value={{ user, loading, loginUser, logoutUser }}>
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  return useContext(AuthContext)
}