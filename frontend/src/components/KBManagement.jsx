import React, { useState, useEffect } from 'react'
import { adminAPI } from '../services/api'

function KBManagement() {
  const [kbStatus, setKbStatus] = useState(null)
  const [uploading, setUploading] = useState(false)
  const [entries, setEntries] = useState([])

  useEffect(() => {
    loadKBStatus()
    loadKBEntries()
  }, [])

  const loadKBStatus = async () => {
    try {
      const response = await adminAPI.getKBStatus()
      setKbStatus(response.data)
    } catch (error) {
      console.error('Error loading KB status:', error)
    }
  }

  const loadKBEntries = async () => {
    try {
      const response = await adminAPI.getKBEntries()
      setEntries(response.data.kb_entries || [])
    } catch (error) {
      console.error('Error loading KB entries:', error)
    }
  }

  const handleFileUpload = async (e) => {
    e.preventDefault()
    const fileInput = document.getElementById('kb-file')
    if (!fileInput.files[0]) {
      alert('Please select a file to upload')
      return
    }

    setUploading(true)
    try {
      await adminAPI.uploadKB(fileInput.files[0])
      alert('Knowledge base uploaded and processed successfully!')
      loadKBStatus()
      fileInput.value = ''
    } catch (error) {
      alert('Error uploading knowledge base file')
    } finally {
      setUploading(false)
    }
  }

  return (
    <div className="space-y-6">
      {/* KB Status */}
      <div className="bg-blue-50 rounded-lg p-4">
        <h4 className="font-semibold text-blue-800 mb-2">Current KB Status</h4>
        {kbStatus ? (
          <div className="space-y-2">
            <p><strong>File:</strong> {kbStatus.file_path}</p>
            <p><strong>Exists:</strong> {kbStatus.exists ? 'Yes' : 'No'}</p>
            {kbStatus.exists && (
              <>
                <p><strong>Size:</strong> {(kbStatus.file_size / 1024).toFixed(2)} KB</p>
                <p><strong>Last Modified:</strong> {
                  kbStatus.last_modified ? new Date(kbStatus.last_modified * 1000).toLocaleString() : 'Unknown'
                }</p>
              </>
            )}
          </div>
        ) : (
          <p>Loading KB status...</p>
        )}
      </div>

      {/* KB Upload */}
      <div className="bg-white rounded-lg p-6 border">
        <h4 className="text-lg font-semibold mb-4">Upload Knowledge Base</h4>
        <form onSubmit={handleFileUpload} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Select KB File (.txt)
            </label>
            <input
              type="file"
              id="kb-file"
              accept=".txt"
              required
              className="block w-full text-sm text-gray-500 file:mr-4 file:py-2 file:px-4 file:rounded-full file:border-0 file:text-sm file:font-semibold file:bg-blue-50 file:text-blue-700 hover:file:bg-blue-100"
            />
            <p className="text-xs text-gray-500 mt-1">
              Upload a .txt file to replace the current knowledge base
            </p>
          </div>
          <div className="flex justify-end">
            <button
              type="submit"
              disabled={uploading}
              className="px-4 py-2 bg-purple-500 text-white rounded-md hover:bg-purple-600 disabled:opacity-50"
            >
              {uploading ? 'Uploading...' : 'Upload & Replace'}
            </button>
          </div>
        </form>
      </div>

      {/* KB Entries */}
      <div className="bg-white rounded-lg p-6 border">
        <h4 className="text-lg font-semibold mb-4">Knowledge Base Entries</h4>
        {entries.length === 0 ? (
          <p className="text-gray-500">No KB entries found</p>
        ) : (
          <div className="space-y-3">
            {entries.map((entry, index) => (
              <div key={index} className="border rounded-lg p-4">
                <h5 className="font-semibold text-gray-800">KB Entry {entry.kb_id}</h5>
                <p className="text-sm text-gray-600 mt-1">{entry.use_case}</p>
                {entry.required_info && (
                  <div className="mt-2">
                    <h6 className="font-medium text-sm text-gray-700">Required Info:</h6>
                    <ul className="text-sm text-gray-600 list-disc list-inside">
                      {Array.isArray(entry.required_info) ? (
                        entry.required_info.map((info, idx) => (
                          <li key={idx}>{info}</li>
                        ))
                      ) : (
                        <li>{entry.required_info}</li>
                      )}
                    </ul>
                  </div>
                )}
                {entry.solution_steps && (
                  <div className="mt-2">
                    <h6 className="font-medium text-sm text-gray-700">Solution Steps:</h6>
                    <ul className="text-sm text-gray-600 list-disc list-inside">
                      {Array.isArray(entry.solution_steps) ? (
                        entry.solution_steps.map((step, idx) => (
                          <li key={idx}>{step}</li>
                        ))
                      ) : (
                        <li>{entry.solution_steps}</li>
                      )}
                    </ul>
                  </div>
                )}
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}

export default KBManagement