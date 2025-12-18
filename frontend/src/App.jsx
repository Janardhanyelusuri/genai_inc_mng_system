import React from 'react'
import { Routes, Route, Navigate } from 'react-router-dom'
import { AuthProvider, useAuth } from './contexts/AuthContext'
import Login from './components/Login'
import UserApp from './components/UserApp'
import AdminDashboard from './components/AdminDashboard'
import './index.css'

function AppRoutes() {
  const { user, admin, loading } = useAuth()

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-100 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading...</p>
        </div>
      </div>
    )
  }

  return (
    <Routes>
      <Route 
        path="/login" 
        element={!user && !admin ? <Login /> : <Navigate to={admin ? "/admin" : "/"} />} 
      />
      <Route 
        path="/admin/*" 
        element={admin ? <AdminDashboard /> : <Navigate to="/login" />} 
      />
      <Route 
        path="/" 
        element={user ? <UserApp /> : <Navigate to="/login" />} 
      />
      <Route path="*" element={<Navigate to="/" />} />
    </Routes>
  )
}

function App() {
  return (
    <AuthProvider>
      <AppRoutes />
    </AuthProvider>
  )
}

export default App
