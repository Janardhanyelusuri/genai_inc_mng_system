import React, { useState, useEffect } from 'react'
import { useAuth } from '../contexts/AuthContext'
import { adminAPI } from '../services/api'
import IncidentManagement from './IncidentManagement'
import UserManagement from './UserManagement'
import KBManagement from './KBManagement'

function AdminDashboard() {
  const [activeTab, setActiveTab] = useState('incidents')
  const [statistics, setStatistics] = useState({})
  const [loading, setLoading] = useState(true)
  
  const { admin, logoutAdmin } = useAuth()

  useEffect(() => {
    loadStatistics()
  }, [])

  const loadStatistics = async () => {
    try {
      const response = await adminAPI.getIncidents()
      setStatistics(response.data.statistics)
    } catch (error) {
      console.error('Error loading statistics:', error)
    } finally {
      setLoading(false)
    }
  }

  const renderTabContent = () => {
    switch (activeTab) {
      case 'incidents':
        return <IncidentManagement />
      case 'users':
        return <UserManagement />
      case 'kb':
        return <KBManagement />
      default:
        return <IncidentManagement />
    }
  }

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-100 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading dashboard...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="bg-gray-100 min-h-screen">
      {/* Navigation Bar */}
      <nav className="bg-blue-600 text-white shadow-lg">
        <div className="container mx-auto px-4">
          <div className="flex justify-between items-center py-4">
            <div className="flex items-center space-x-3">
              <i className="fas fa-cog text-2xl"></i>
              <h1 className="text-xl font-bold">Admin Dashboard</h1>
            </div>
            <div className="flex items-center space-x-4">
              <div className="flex items-center space-x-2 bg-blue-700 px-3 py-2 rounded-lg">
                <i className="fas fa-chart-bar"></i>
                <span>Incident Management</span>
              </div>
              <button 
                onClick={logoutAdmin}
                className="bg-red-600 text-white px-4 py-2 rounded-lg hover:bg-red-700 transition duration-200"
              >
                <i className="fas fa-sign-out-alt mr-2"></i>Logout
              </button>
            </div>
          </div>
        </div>
      </nav>

      <div className="container mx-auto px-4 py-8">
        {/* Header */}
        <div className="bg-white rounded-lg shadow-md p-6 mb-6">
          <div className="flex justify-between items-center">
            <div>
              <h1 className="text-3xl font-bold text-gray-800">Incident Management Dashboard</h1>
              <p className="text-gray-600">Manage incidents, users and enrich knowledge base</p>
            </div>
          </div>
        </div>

        {/* Statistics Cards */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-6">
          <div className="card-hover bg-blue-500 text-white rounded-lg shadow-lg p-6">
            <div className="flex items-center">
              <div className="flex-shrink-0">
                <i className="fas fa-list text-3xl"></i>
              </div>
              <div className="ml-4">
                <h3 className="text-2xl font-bold">
                  {Object.values(statistics).reduce((a, b) => a + b, 0)}
                </h3>
                <p className="text-blue-100">Total Incidents</p>
              </div>
            </div>
          </div>
          
          <div className="card-hover bg-yellow-500 text-white rounded-lg shadow-lg p-6">
            <div className="flex items-center">
              <div className="flex-shrink-0">
                <i className="fas fa-clock text-3xl"></i>
              </div>
              <div className="ml-4">
                <h3 className="text-2xl font-bold">{statistics['Pending Info'] || 0}</h3>
                <p className="text-yellow-100">Pending Info</p>
              </div>
            </div>
          </div>
          
          <div className="card-hover bg-orange-500 text-white rounded-lg shadow-lg p-6">
            <div className="flex items-center">
              <div className="flex-shrink-0">
                <i className="fas fa-folder-open text-3xl"></i>
              </div>
              <div className="ml-4">
                <h3 className="text-2xl font-bold">{statistics.Open || 0}</h3>
                <p className="text-orange-100">Open</p>
              </div>
            </div>
          </div>
          
          <div className="card-hover bg-green-500 text-white rounded-lg shadow-lg p-6">
            <div className="flex items-center">
              <div className="flex-shrink-0">
                <i className="fas fa-check text-3xl"></i>
              </div>
              <div className="ml-4">
                <h3 className="text-2xl font-bold">{statistics.Resolved || 0}</h3>
                <p className="text-green-100">Resolved</p>
              </div>
            </div>
          </div>
        </div>

        {/* Tab Navigation */}
        <div className="bg-white rounded-lg shadow-md p-6 mb-6">
          <div className="flex border-b border-gray-200">
            <button
              onClick={() => setActiveTab('incidents')}
              className={`px-4 py-2 font-medium border-b-2 ${
                activeTab === 'incidents'
                  ? 'border-blue-500 text-blue-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700'
              }`}
            >
              <i className="fas fa-list mr-2"></i>Incidents
            </button>
            <button
              onClick={() => setActiveTab('users')}
              className={`px-4 py-2 font-medium border-b-2 ${
                activeTab === 'users'
                  ? 'border-blue-500 text-blue-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700'
              }`}
            >
              <i className="fas fa-users mr-2"></i>User Management
            </button>
            <button
              onClick={() => setActiveTab('kb')}
              className={`px-4 py-2 font-medium border-b-2 ${
                activeTab === 'kb'
                  ? 'border-blue-500 text-blue-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700'
              }`}
            >
              <i className="fas fa-book mr-2"></i>Knowledge Base
            </button>
          </div>

          {/* Tab Content */}
          <div className="mt-6">
            {renderTabContent()}
          </div>
        </div>
      </div>
    </div>
  )
}

export default AdminDashboard