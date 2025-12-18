import React, { createContext, useState, useContext, useEffect } from 'react'
import { authAPI } from '../services/api'

const AuthContext = createContext()

export function useAuth() {
  return useContext(AuthContext)
}

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [admin, setAdmin] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    checkAuthStatus()
  }, [])

  const checkAuthStatus = async () => {
    try {
      // Check user auth
      const userResponse = await authAPI.checkUserAuth()
      if (userResponse.data.authenticated) {
        setUser({ username: 'user' }) // You might want to get actual user data
        setLoading(false)
        return
      }

      // Check admin auth
      const adminResponse = await authAPI.checkAdminAuth()
      if (adminResponse.data.authenticated) {
        setAdmin({ username: 'admin' }) // You might want to get actual admin data
      }
    } catch (error) {
      console.log('Not authenticated')
    } finally {
      setLoading(false)
    }
  }

  const loginUser = async (username, password) => {
    try {
      const response = await authAPI.userLogin(username, password)
      setUser({ username })
      return { success: true, data: response.data }
    } catch (error) {
      return { success: false, error: error.response?.data?.detail || 'Login failed' }
    }
  }

  const loginAdmin = async (username, password) => {
    try {
      const response = await authAPI.adminLogin(username, password)
      setAdmin({ username })
      return { success: true, data: response.data }
    } catch (error) {
      return { success: false, error: error.response?.data?.detail || 'Login failed' }
    }
  }

  const logoutUser = async () => {
    try {
      await authAPI.userLogout()
    } catch (error) {
      console.error('Logout error:', error)
    } finally {
      setUser(null)
    }
  }

  const logoutAdmin = async () => {
    try {
      await authAPI.adminLogout()
    } catch (error) {
      console.error('Logout error:', error)
    } finally {
      setAdmin(null)
    }
  }

  const value = {
    user,
    admin,
    loading,
    loginUser,
    loginAdmin,
    logoutUser,
    logoutAdmin,
    checkAuthStatus
  }

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  )
}