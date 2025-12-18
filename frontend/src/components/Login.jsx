import React, { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../contexts/AuthContext'

function Login() {
  const [activeTab, setActiveTab] = useState('user')
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [message, setMessage] = useState('')
  const [loading, setLoading] = useState(false)
  
  const { loginUser, loginAdmin } = useAuth()
  const navigate = useNavigate()

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!username || !password) {
      setMessage('Please enter both username and password')
      return
    }

    setLoading(true)
    setMessage('')

    try {
      let result
      if (activeTab === 'user') {
        result = await loginUser(username, password)
      } else {
        result = await loginAdmin(username, password)
      }

      if (result.success) {
        setMessage('Login successful! Redirecting...')
        setTimeout(() => {
          navigate(activeTab === 'user' ? '/' : '/admin')
        }, 1000)
      } else {
        setMessage(result.error)
      }
    } catch (error) {
      setMessage('Login failed. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-gray-100 flex items-center justify-center">
      <div className="max-w-md w-full bg-white rounded-lg shadow-md p-8">
        <div className="text-center mb-8">
          <i className="fas fa-headset text-blue-600 text-5xl mb-4"></i>
          <h1 className="text-3xl font-bold text-gray-800">IT Helpdesk Assistant</h1>
          <p className="text-gray-600 mt-2">Please choose your login type</p>
        </div>

        <div className="grid grid-cols-2 gap-4 mb-6">
          <button
            onClick={() => setActiveTab('user')}
            className={`py-3 rounded-lg transition duration-200 font-semibold ${
              activeTab === 'user'
                ? 'bg-blue-600 text-white'
                : 'bg-blue-500 text-white hover:bg-blue-600'
            }`}
          >
            <i className="fas fa-user mr-2"></i>User Login
          </button>
          <button
            onClick={() => setActiveTab('admin')}
            className={`py-3 rounded-lg transition duration-200 font-semibold ${
              activeTab === 'admin'
                ? 'bg-green-600 text-white'
                : 'bg-green-500 text-white hover:bg-green-600'
            }`}
          >
            <i className="fas fa-cog mr-2"></i>Admin Login
          </button>
        </div>

        <form onSubmit={handleSubmit}>
          <div className="mb-4">
            <label className="block text-gray-700 text-sm font-bold mb-2">
              Username
            </label>
            <input
              type="text"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              required
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
              placeholder="Enter your username"
            />
          </div>
          
          <div className="mb-6">
            <label className="block text-gray-700 text-sm font-bold mb-2">
              Password
            </label>
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
              placeholder="Enter your password"
            />
          </div>
          
          <button
            type="submit"
            disabled={loading}
            className={`w-full py-2 rounded-lg transition duration-200 font-semibold ${
              activeTab === 'user'
                ? 'bg-blue-600 hover:bg-blue-700'
                : 'bg-green-600 hover:bg-green-700'
            } text-white disabled:opacity-50`}
          >
            {loading ? (
              <span>Logging in...</span>
            ) : (
              <span>
                <i className="fas fa-sign-in-alt mr-2"></i>
                Login as {activeTab === 'user' ? 'User' : 'Admin'}
              </span>
            )}
          </button>
        </form>

        {message && (
          <div
            className={`mt-4 text-center ${
              message.includes('successful') ? 'text-green-600' : 'text-red-600'
            }`}
          >
            {message}
          </div>
        )}
      </div>
    </div>
  )
}

export default Login