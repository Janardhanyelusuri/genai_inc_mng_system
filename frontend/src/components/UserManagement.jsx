import React, { useState, useEffect } from 'react'
import { authAPI } from '../services/api'

function UserManagement() {
  const [users, setUsers] = useState([])
  const [activeTab, setActiveTab] = useState('view')
  const [newUser, setNewUser] = useState({ username: '', password: '' })
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    if (activeTab === 'view') {
      loadUsers()
    }
  }, [activeTab])

  const loadUsers = async () => {
    try {
      const response = await authAPI.getUsers()
      setUsers(response.data.users)
    } catch (error) {
      console.error('Error loading users:', error)
      alert('Error loading users')
    }
  }

  const createUser = async (e) => {
    e.preventDefault()
    if (!newUser.username || !newUser.password) {
      alert('Please enter both username and password')
      return
    }

    setLoading(true)
    try {
      await authAPI.createUser(newUser.username, newUser.password)
      alert('User created successfully!')
      setNewUser({ username: '', password: '' })
      setActiveTab('view')
    } catch (error) {
      alert(error.response?.data?.detail || 'Error creating user')
    } finally {
      setLoading(false)
    }
  }

  const deleteUser = async (userId) => {
    if (!window.confirm('Are you sure you want to delete this user? This action cannot be undone.')) {
      return
    }

    try {
      await authAPI.deleteUser(userId)
      alert('User deleted successfully!')
      loadUsers()
    } catch (error) {
      alert('Error deleting user')
    }
  }

  return (
    <div>
      {/* Tabs */}
      <div className="flex border-b border-gray-200 mb-6">
        <button
          onClick={() => setActiveTab('view')}
          className={`px-4 py-2 font-medium border-b-2 ${
            activeTab === 'view'
              ? 'border-blue-500 text-blue-600'
              : 'border-transparent text-gray-500 hover:text-gray-700'
          }`}
        >
          View Users
        </button>
        <button
          onClick={() => setActiveTab('create')}
          className={`px-4 py-2 font-medium border-b-2 ${
            activeTab === 'create'
              ? 'border-blue-500 text-blue-600'
              : 'border-transparent text-gray-500 hover:text-gray-700'
          }`}
        >
          Create User
        </button>
      </div>

      {/* View Users Content */}
      {activeTab === 'view' && (
        <div>
          <h4 className="text-lg font-semibold mb-4">Existing Users</h4>
          <div className="space-y-3 max-h-96 overflow-y-auto">
            {users.length === 0 ? (
              <p className="text-gray-500 text-center py-4">No users found</p>
            ) : (
              users.map((user) => (
                <div key={user.id} className="user-card">
                  <div className="flex justify-between items-center">
                    <div>
                      <h4 className="font-semibold text-gray-800">{user.username}</h4>
                      <p className="text-sm text-gray-600">
                        ID: {user.id} | Created: {new Date(user.created_at).toLocaleDateString()}
                      </p>
                    </div>
                    <button
                      onClick={() => deleteUser(user.id)}
                      className="text-red-600 hover:text-red-800"
                      title="Delete User"
                    >
                      <i className="fas fa-trash"></i>
                    </button>
                  </div>
                </div>
              ))
            )}
          </div>
        </div>
      )}

      {/* Create User Content */}
      {activeTab === 'create' && (
        <form onSubmit={createUser} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700">Username</label>
            <input
              type="text"
              value={newUser.username}
              onChange={(e) => setNewUser({ ...newUser, username: e.target.value })}
              required
              className="mt-1 block w-full border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
            <p className="text-xs text-gray-500 mt-1">Username must be unique</p>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700">Password</label>
            <input
              type="password"
              value={newUser.password}
              onChange={(e) => setNewUser({ ...newUser, password: e.target.value })}
              required
              className="mt-1 block w-full border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>
          <div className="flex justify-end space-x-3 pt-4">
            <button
              type="button"
              onClick={() => setActiveTab('view')}
              className="px-4 py-2 border border-gray-300 rounded-md text-gray-700 hover:bg-gray-50"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={loading}
              className="px-4 py-2 bg-green-500 text-white rounded-md hover:bg-green-600 disabled:opacity-50"
            >
              {loading ? 'Creating...' : 'Create User'}
            </button>
          </div>
        </form>
      )}
    </div>
  )
}

export default UserManagement