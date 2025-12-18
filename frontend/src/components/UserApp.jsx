import React, { useState, useRef, useEffect } from 'react'
import { useAuth } from '../contexts/AuthContext'
import { chatAPI } from '../services/api'

function UserApp() {
  const [messages, setMessages] = useState([])
  const [inputMessage, setInputMessage] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const [chatStatus, setChatStatus] = useState('Ready to help')
  
  const { user, logoutUser } = useAuth()
  const messagesEndRef = useRef(null)

  const quickActions = [
    {
      title: 'Email Issues',
      description: 'Outlook, Gmail, email client problems',
      icon: 'fas fa-envelope text-blue-500',
      message: 'My Outlook is not opening, I get an error message when trying to open it.'
    },
    {
      title: 'Network Issues',
      description: 'WiFi, VPN, internet connectivity',
      icon: 'fas fa-wifi text-green-500',
      message: 'I cannot connect to WiFi on my laptop, it shows no networks available.'
    },
    {
      title: 'Ticket Status',
      description: 'Check incident status and updates',
      icon: 'fas fa-ticket-alt text-purple-500',
      message: 'I want to check the status of my incident ticket.'
    },
    {
      title: 'Password Reset',
      description: 'Account access, password issues',
      icon: 'fas fa-key text-red-500',
      message: 'I forgot my password and need to reset it for my account.'
    },
    {
      title: 'Performance Issues',
      description: 'Slow computer, system performance',
      icon: 'fas fa-desktop text-yellow-500',
      message: 'My computer is running very slow and freezing frequently.'
    },
    {
      title: 'Software Installation',
      description: 'App installation, software setup',
      icon: 'fas fa-download text-indigo-500',
      message: 'I need help installing software on my work computer.'
    }
  ]

  useEffect(() => {
    // Add welcome message
    if (messages.length === 0) {
      setMessages([{
        id: 1,
        text: "Hello! I'm your IT Helpdesk Assistant. I can help you with technical issues, password resets, software problems, or check your ticket status. How can I assist you today?",
        sender: 'bot',
        timestamp: new Date()
      }])
    }
  }, [])

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  const sendMessage = async (messageText) => {
    if (!messageText.trim() || isLoading) return

    const userMessage = {
      id: Date.now(),
      text: messageText,
      sender: 'user',
      timestamp: new Date()
    }

    setMessages(prev => [...prev, userMessage])
    setInputMessage('')
    setIsLoading(true)
    setChatStatus('AI is thinking...')

    try {
      const response = await chatAPI.sendMessage(messageText)
      
      const botMessage = {
        id: Date.now() + 1,
        text: response.data.reply,
        sender: 'bot',
        timestamp: new Date()
      }

      setMessages(prev => [...prev, botMessage])
      setChatStatus(`Last message: ${new Date().toLocaleTimeString()}`)
    } catch (error) {
      const errorMessage = {
        id: Date.now() + 1,
        text: 'Sorry, there was an error processing your request. Please try again.',
        sender: 'bot',
        timestamp: new Date()
      }
      setMessages(prev => [...prev, errorMessage])
      setChatStatus('Error occurred')
    } finally {
      setIsLoading(false)
    }
  }

  const handleSubmit = (e) => {
    e.preventDefault()
    sendMessage(inputMessage)
  }

  const handleQuickAction = (message) => {
    sendMessage(message)
  }

  const clearChat = async () => {
    if (window.confirm('Are you sure you want to clear the chat history? This action cannot be undone.')) {
      try {
        await chatAPI.clearChat()
        setMessages([{
          id: Date.now(),
          text: "Hello! I'm your IT Helpdesk Assistant. How can I help you today?",
          sender: 'bot',
          timestamp: new Date()
        }])
        setChatStatus('Chat cleared')
      } catch (error) {
        alert('Error clearing chat history')
      }
    }
  }

  const formatBotResponse = (text) => {
    if (!text) return text

    // Format incident status responses
    if (text.includes('**Open**') || text.includes('**Pending Info**') || text.includes('**Resolved**') || 
        text.includes('**User Demand:**') || text.includes('**Collected Information:**') || text.includes('**Solution Steps:**')) {
      return formatIncidentStatus(text)
    }

    // Escape HTML for regular messages
    return text.replace(/</g, '&lt;').replace(/>/g, '&gt;')
  }

  const formatIncidentStatus = (text) => {
    let formatted = text.replace(/</g, '&lt;').replace(/>/g, '&gt;')
    
    // Format status badges
    formatted = formatted.replace(/\*\*Open\*\*/g, '<span class="status-badge status-open">Open</span>')
    formatted = formatted.replace(/\*\*Pending Info\*\*/g, '<span class="status-badge status-pending">Pending Info</span>')
    formatted = formatted.replace(/\*\*Resolved\*\*/g, '<span class="status-badge status-resolved">Resolved</span>')
    
    // Format section headers
    formatted = formatted.replace(/\*\*User Demand:\*\*/g, '<div class="section-header">📋 User Demand</div>')
    formatted = formatted.replace(/\*\*Collected Information:\*\*/g, '<div class="section-header">📊 Collected Information</div>')
    formatted = formatted.replace(/\*\*Solution Steps:\*\*/g, '<div class="section-header">🛠️ Solution Steps</div>')
    
    // Format incident IDs
    formatted = formatted.replace(/INC\d+/g, '<span class="incident-id">$&</span>')
    
    return `<div class="incident-status">${formatted}</div>`
  }

  return (
    <div className="bg-gray-100 min-h-screen">
      {/* Navigation Bar */}
      <nav className="bg-blue-600 text-white shadow-lg">
        <div className="container mx-auto px-4">
          <div className="flex justify-between items-center py-4">
            <div className="flex items-center space-x-3">
              <i className="fas fa-headset text-2xl"></i>
              <h1 className="text-xl font-bold">IT Helpdesk Assistant</h1>
            </div>
            <div className="flex items-center space-x-4">
              <button 
                onClick={clearChat}
                className="bg-red-500 text-white px-4 py-2 rounded-lg hover:bg-red-600 transition duration-200"
              >
                <i className="fas fa-trash mr-2"></i>Clear Chat
              </button>
              <button 
                onClick={logoutUser}
                className="bg-red-600 text-white px-4 py-2 rounded-lg hover:bg-red-700 transition duration-200"
              >
                <i className="fas fa-sign-out-alt mr-2"></i>Logout
              </button>
            </div>
          </div>
        </div>
      </nav>

      {/* Main Content */}
      <div className="container mx-auto px-4 py-8">
        <div className="max-w-4xl mx-auto">
          {/* Welcome Card */}
          <div className="bg-white rounded-lg shadow-md p-6 mb-6">
            <div className="flex items-center space-x-4">
              <div className="bg-blue-100 p-3 rounded-full">
                <i className="fas fa-robot text-blue-600 text-2xl"></i>
              </div>
              <div>
                <h2 className="text-2xl font-bold text-gray-800">Welcome to IT Support</h2>
                <p className="text-gray-600">I can help you with technical issues or check your ticket status. How can I assist you today?</p>
              </div>
            </div>
          </div>

          {/* Quick Actions */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
            {quickActions.map((action, index) => (
              <div
                key={index}
                className="quick-action bg-white rounded-lg shadow-md p-4 text-center hover:shadow-lg transition duration-200 cursor-pointer border-2 border-transparent hover:border-blue-300"
                onClick={() => handleQuickAction(action.message)}
              >
                <i className={`${action.icon} text-2xl mb-2`}></i>
                <h3 className="font-semibold text-gray-800">{action.title}</h3>
                <p className="text-sm text-gray-600">{action.description}</p>
              </div>
            ))}
          </div>

          {/* Chat Container */}
          <div className="bg-white rounded-lg shadow-md p-6">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-lg font-semibold text-gray-800">Chat with Support</h3>
              <div className="text-sm text-gray-500">
                {chatStatus}
              </div>
            </div>

            <div className="chat-container mb-4 p-4 border rounded-lg bg-gray-50 min-h-64">
              {messages.length === 0 ? (
                <div className="text-center text-gray-500 py-8">
                  <i className="fas fa-comments text-4xl mb-3 text-gray-300"></i>
                  <p className="text-lg font-medium text-gray-400">Start a conversation</p>
                  <p className="text-sm text-gray-400 mt-1">Click on any quick action above or type your message below</p>
                </div>
              ) : (
                messages.map((message) => (
                  <div
                    key={message.id}
                    className={`max-w-full rounded-lg p-4 mb-3 ${
                      message.sender === 'user'
                        ? 'user-message ml-auto bg-blue-600 text-white max-w-xs md:max-w-md'
                        : 'bot-message bg-gray-100 text-gray-800 border border-gray-200'
                    }`}
                  >
                    <div 
                      className="message-content"
                      dangerouslySetInnerHTML={{ 
                        __html: message.sender === 'bot' ? formatBotResponse(message.text) : message.text 
                      }}
                    />
                    <div className={`text-xs mt-2 opacity-70 ${message.sender === 'user' ? 'text-blue-100' : 'text-gray-500'}`}>
                      {message.timestamp.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })} 
                      {message.sender === 'user' ? ' · You' : ' · Assistant'}
                    </div>
                  </div>
                ))
              )}
              {isLoading && (
                <div className="flex items-center space-x-2 text-gray-500">
                  <div className="flex space-x-1">
                    <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce"></div>
                    <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0.1s' }}></div>
                    <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></div>
                  </div>
                  <span className="text-sm">AI is thinking...</span>
                </div>
              )}
              <div ref={messagesEndRef} />
            </div>

            {/* Chat Input */}
            <form onSubmit={handleSubmit} className="flex space-x-2">
              <input
                type="text"
                value={inputMessage}
                onChange={(e) => setInputMessage(e.target.value)}
                placeholder="Describe your issue or ask about ticket status..."
                className="flex-1 border border-gray-300 rounded-lg px-4 py-3 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                disabled={isLoading}
              />
              <button
                type="submit"
                disabled={isLoading || !inputMessage.trim()}
                className="bg-blue-600 text-white px-6 py-3 rounded-lg hover:bg-blue-700 transition duration-200 font-semibold disabled:opacity-50"
              >
                <i className="fas fa-paper-plane mr-2"></i>Send
              </button>
            </form>
          </div>
        </div>
      </div>
    </div>
  )
}

export default UserApp