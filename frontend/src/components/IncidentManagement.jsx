import React, { useState, useEffect } from 'react'
import { adminAPI } from '../services/api'

function IncidentManagement() {
  const [incidents, setIncidents] = useState([])
  const [filter, setFilter] = useState('all')
  const [selectedIncident, setSelectedIncident] = useState(null)
  const [showModal, setShowModal] = useState(false)
  const [showEnrichModal, setShowEnrichModal] = useState(false)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadIncidents()
  }, [filter])

  const loadIncidents = async () => {
    try {
      const response = await adminAPI.getIncidents(filter)
      setIncidents(response.data.incidents)
    } catch (error) {
      console.error('Error loading incidents:', error)
      alert('Error loading incidents')
    } finally {
      setLoading(false)
    }
  }

  const handleStatusUpdate = async (incidentId, newStatus) => {
    try {
      await adminAPI.updateIncidentStatus(incidentId, newStatus)
      await loadIncidents()
      setShowModal(false)
    } catch (error) {
      alert('Error updating status')
    }
  }

  const handleSolutionUpdate = async (incidentId, solutionSteps) => {
    try {
      await adminAPI.updateIncidentSolution(incidentId, solutionSteps)
      alert('Solution steps updated successfully!')
    } catch (error) {
      alert('Error updating solution steps')
    }
  }

  const handleEnrichKB = async (incidentId, useCase, requiredInfo, solutionSteps, kbId) => {
    try {
      await adminAPI.enrichKB(incidentId, useCase, requiredInfo, solutionSteps, kbId)
      alert('Knowledge base enriched successfully!')
      setShowEnrichModal(false)
      await loadIncidents()
    } catch (error) {
      alert('Error enriching knowledge base')
    }
  }

  const formatDateTime = (dateString) => {
    if (!dateString) return 'N/A'
    try {
      const date = new Date(dateString)
      return date.toLocaleString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
        hour: 'numeric',
        minute: '2-digit',
        hour12: true
      })
    } catch (error) {
      return 'Invalid Date'
    }
  }

  if (loading) {
    return (
      <div className="text-center py-8">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600 mx-auto"></div>
        <p className="mt-2 text-gray-600">Loading incidents...</p>
      </div>
    )
  }

  return (
    <div>
      {/* Filter and Controls */}
      <div className="flex flex-wrap gap-4 items-center mb-6">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">Filter by Status</label>
          <select
            value={filter}
            onChange={(e) => setFilter(e.target.value)}
            className="border border-gray-300 rounded-md px-3 py-2"
          >
            <option value="all">All Incidents</option>
            <option value="Pending Info">Pending Info</option>
            <option value="Open">Open</option>
            <option value="Resolved">Resolved</option>
          </select>
        </div>
        <div className="ml-auto">
          <span className="text-sm text-gray-600">
            {filter === 'all' ? 'Showing all incidents' : `Filtered by: ${filter}`}
          </span>
        </div>
      </div>

      {/* Incidents Table */}
      <div className="bg-white rounded-lg shadow-md">
        <div className="overflow-x-auto">
          <table className="min-w-full bg-white">
            <thead>
              <tr className="bg-gray-200 text-gray-700">
                <th className="py-3 px-4 text-left">Incident ID</th>
                <th className="py-3 px-4 text-left">User Demand</th>
                <th className="py-3 px-4 text-left">Status</th>
                <th className="py-3 px-4 text-left">KB ID</th>
                <th className="py-3 px-4 text-left">Created At</th>
                <th className="py-3 px-4 text-left">Actions</th>
              </tr>
            </thead>
            <tbody>
              {incidents.map((incident) => (
                <tr key={incident.incident_id} className="border-b hover:bg-gray-50">
                  <td className="py-3 px-4 font-mono text-sm">{incident.incident_id}</td>
                  <td className="py-3 px-4 max-w-xs truncate" title={incident.user_demand}>
                    {incident.user_demand}
                  </td>
                  <td className="py-3 px-4">
                    <span className={`px-2 py-1 rounded-full text-xs font-medium ${
                      incident.status === 'Resolved' ? 'bg-green-100 text-green-800' :
                      incident.status === 'Open' ? 'bg-orange-100 text-orange-800' :
                      'bg-yellow-100 text-yellow-800'
                    }`}>
                      {incident.status}
                    </span>
                  </td>
                  <td className="py-3 px-4">
                    {incident.kb_id ? (
                      <span className="bg-purple-100 text-purple-800 px-2 py-1 rounded-full text-xs">
                        KB:{incident.kb_id}
                      </span>
                    ) : (
                      <span className="text-gray-400 text-xs">Not in KB</span>
                    )}
                  </td>
                  <td className="py-3 px-4 text-sm">{formatDateTime(incident.created_on)}</td>
                  <td className="py-3 px-4">
                    <div className="flex space-x-2">
                      <button
                        onClick={() => {
                          setSelectedIncident(incident)
                          setShowModal(true)
                        }}
                        className="text-blue-600 hover:text-blue-800"
                        title="View Details"
                      >
                        <i className="fas fa-eye"></i>
                      </button>
                      {!incident.kb_id && (
                        <button
                          onClick={() => {
                            setSelectedIncident(incident)
                            setShowEnrichModal(true)
                          }}
                          className="text-green-600 hover:text-green-800"
                          title="Add to KB"
                        >
                          <i className="fas fa-plus"></i>
                        </button>
                      )}
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        
        {incidents.length === 0 && (
          <div className="text-center py-8 text-gray-500">
            No incidents found
          </div>
        )}
      </div>

      {/* Incident Details Modal - FIXED: Added Collected Information */}
      {showModal && selectedIncident && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg p-6 max-w-2xl w-full max-h-[80vh] overflow-y-auto">
            <div className="flex justify-between items-center mb-4">
              <h3 className="text-xl font-bold">Incident: {selectedIncident.incident_id}</h3>
              <button
                onClick={() => setShowModal(false)}
                className="text-gray-500 hover:text-gray-700"
              >
                <i className="fas fa-times"></i>
              </button>
            </div>
            
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700">User Demand</label>
                <p className="mt-1 p-2 bg-gray-50 rounded">{selectedIncident.user_demand}</p>
              </div>
              
              <div>
                <label className="block text-sm font-medium text-gray-700">Status</label>
                <select
                  defaultValue={selectedIncident.status}
                  onChange={(e) => handleStatusUpdate(selectedIncident.incident_id, e.target.value)}
                  className="mt-1 block w-full border border-gray-300 rounded-md px-3 py-2"
                >
                  <option value="Pending Info">Pending Info</option>
                  <option value="Open">Open</option>
                  <option value="Resolved">Resolved</option>
                </select>
              </div>
              
              {/* FIX: Added Collected Information Section */}
              <div>
                <label className="block text-sm font-medium text-gray-700">Collected Information</label>
                <div className="mt-1 p-3 bg-gray-50 rounded border max-h-40 overflow-y-auto">
                  {selectedIncident.additional_info && Object.keys(selectedIncident.additional_info).length > 0 ? (
                    Object.entries(selectedIncident.additional_info).map(([key, value]) => (
                      <div key={key} className="mb-2 pb-2 border-b border-gray-200 last:border-b-0">
                        <span className="font-semibold text-blue-600">{key}:</span>
                        <span className="ml-2 text-gray-800">{value || 'Not provided'}</span>
                      </div>
                    ))
                  ) : (
                    <p className="text-gray-500 text-center py-2">No information collected yet</p>
                  )}
                </div>
              </div>
              
              <div>
                <label className="block text-sm font-medium text-gray-700">Solution Steps</label>
                <textarea
                  defaultValue={selectedIncident.solution_steps || ''}
                  rows="4"
                  className="mt-1 block w-full border border-gray-300 rounded-md px-3 py-2"
                  placeholder="Enter solution steps..."
                />
                <button
                  onClick={() => {
                    const textarea = document.querySelector('textarea')
                    handleSolutionUpdate(selectedIncident.incident_id, textarea.value)
                  }}
                  className="mt-2 bg-blue-500 text-white px-4 py-2 rounded hover:bg-blue-600"
                >
                  <i className="fas fa-save mr-2"></i>Update Solution
                </button>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Enrich KB Modal - FIXED: Pre-populate required info from collected information */}
      {showEnrichModal && selectedIncident && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg p-6 max-w-2xl w-full max-h-[80vh] overflow-y-auto">
            <div className="flex justify-between items-center mb-4">
              <h3 className="text-xl font-bold">Enrich Knowledge Base</h3>
              <button
                onClick={() => setShowEnrichModal(false)}
                className="text-gray-500 hover:text-gray-700"
              >
                <i className="fas fa-times"></i>
              </button>
            </div>
            
            <EnrichKBForm
              incident={selectedIncident}
              onSubmit={handleEnrichKB}
              onCancel={() => setShowEnrichModal(false)}
            />
          </div>
        </div>
      )}
    </div>
  )
}

// Separate component for KB enrichment form - FIXED: Pre-populate required info
function EnrichKBForm({ incident, onSubmit, onCancel }) {
  // FIX: Pre-populate required info from collected information
  const getDefaultRequiredInfo = () => {
    if (incident.additional_info && Object.keys(incident.additional_info).length > 0) {
      return Object.keys(incident.additional_info)
        .filter(key => incident.additional_info[key]) // Only include fields with values
        .join('\n')
    }
    return 'Issue Description\nSystem Information\nError Details'
  }

  const [useCase, setUseCase] = useState(incident.user_demand)
  const [requiredInfo, setRequiredInfo] = useState(getDefaultRequiredInfo())
  const [solutionSteps, setSolutionSteps] = useState(incident.solution_steps || '')
  const [kbId, setKbId] = useState('')

  const handleSubmit = (e) => {
    e.preventDefault()
    onSubmit(incident.incident_id, useCase, requiredInfo, solutionSteps, kbId || null)
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <div>
        <label className="block text-sm font-medium text-gray-700">Use Case</label>
        <input
          type="text"
          value={useCase}
          onChange={(e) => setUseCase(e.target.value)}
          required
          className="mt-1 block w-full border border-gray-300 rounded-md px-3 py-2"
        />
      </div>
      
      <div>
        <label className="block text-sm font-medium text-gray-700">Required Info (one per line)</label>
        <textarea
          value={requiredInfo}
          onChange={(e) => setRequiredInfo(e.target.value)}
          required
          rows="4"
          className="mt-1 block w-full border border-gray-300 rounded-md px-3 py-2"
          placeholder="Operating System&#10;Error Message&#10;Account Type"
        />
        <p className="text-xs text-gray-500 mt-1">
          Pre-populated from collected information. Edit as needed.
        </p>
      </div>
      
      <div>
        <label className="block text-sm font-medium text-gray-700">Solution Steps (one per line)</label>
        <textarea
          value={solutionSteps}
          onChange={(e) => setSolutionSteps(e.target.value)}
          required
          rows="6"
          className="mt-1 block w-full border border-gray-300 rounded-md px-3 py-2"
          placeholder="1. Check internet connectivity&#10;2. Verify application version&#10;3. Clear cache and restart"
        />
      </div>
      
      <div>
        <label className="block text-sm font-medium text-gray-700">KB ID (optional)</label>
        <input
          type="number"
          value={kbId}
          onChange={(e) => setKbId(e.target.value)}
          className="mt-1 block w-full border border-gray-300 rounded-md px-3 py-2"
          placeholder="Auto-generate if empty"
        />
      </div>
      
      <div className="flex justify-end space-x-3 pt-4">
        <button
          type="button"
          onClick={onCancel}
          className="px-4 py-2 border border-gray-300 rounded-md text-gray-700 hover:bg-gray-50"
        >
          Cancel
        </button>
        <button
          type="submit"
          className="px-4 py-2 bg-green-500 text-white rounded-md hover:bg-green-600"
        >
          <i className="fas fa-plus mr-2"></i>Add to KB
        </button>
      </div>
    </form>
  )
}

export default IncidentManagement