import React, { useState, useEffect, useRef } from 'react';
import axios from 'axios';
import './ChatBot.css';

export default function ChatBot() {
  const [messages, setMessages] = useState([]);
  const [inputValue, setInputValue] = useState('');
  const [loading, setLoading] = useState(false);
  const [language, setLanguage] = useState('en');
  const [user, setUser] = useState(null);
  const [showAuth, setShowAuth] = useState(true);
  const [authMode, setAuthMode] = useState('login');
  const [authForm, setAuthForm] = useState({
    username: '',
    email: '',
    password: ''
  });
  const messagesEndRef = useRef(null);
  
  // Use production API endpoint or fall back to localhost for development
  const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';

  // Auto-scroll to bottom when new messages arrive
  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  // Check if user is logged in
  useEffect(() => {
    const token = localStorage.getItem('access_token');
    const userData = localStorage.getItem('user');
    if (token && userData) {
      setUser(JSON.parse(userData));
      setShowAuth(false);
    }
  }, []);

  const handleAuthSubmit = async (e) => {
    e.preventDefault();
    try {
      const endpoint = authMode === 'login' ? 'login' : 'register';
      
      // For registration, add password2 field
      const payload = authMode === 'register' 
        ? { ...authForm, password2: authForm.password }
        : authForm;
      
      const response = await axios.post(`${API_URL}/auth/${endpoint}/`, payload);
      
      localStorage.setItem('access_token', response.data.tokens.access);
      localStorage.setItem('refresh_token', response.data.tokens.refresh);
      localStorage.setItem('user', JSON.stringify(response.data.user));
      
      setUser(response.data.user);
      setShowAuth(false);
      setAuthForm({ username: '', email: '', password: '' });
      
      setMessages([{
        id: Date.now(),
        type: 'system',
        text: `Welcome ${response.data.user.username}! 👋 Ask me anything about CAN 2025.`
      }]);
    } catch (error) {
      alert(error.response?.data?.error || error.response?.data?.message || 'Authentication failed');
    }
  };

  const handleLogout = () => {
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
    localStorage.removeItem('user');
    setUser(null);
    setShowAuth(true);
    setMessages([]);
  };

  const handleSendMessage = async (e) => {
    e.preventDefault();
    if (!inputValue.trim()) return;

    // Add user message to chat
    const userMessage = {
      id: Date.now(),
      type: 'user',
      text: inputValue,
      timestamp: new Date().toLocaleTimeString()
    };

    setMessages(prev => [...prev, userMessage]);
    setInputValue('');
    setLoading(true);

    try {
      const token = localStorage.getItem('access_token');
      const response = await axios.post(
        `${API_URL}/chat/`,
        {
          query: inputValue,
          language: language
        },
        {
          headers: {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json'
          }
        }
      );

      // Add assistant response
      const assistantMessage = {
        id: Date.now(),
        type: 'assistant',
        text: response.data.response || 'No response received',
        sources: response.data.sources || [],
        confidence: response.data.confidence || 0
      };

      setMessages(prev => [...prev, assistantMessage]);
    } catch (error) {
      const errorMessage = {
        id: Date.now(),
        type: 'error',
        text: error.response?.data?.error || error.message || 'Failed to get response'
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setLoading(false);
    }
  };

  // Auth UI
  if (showAuth) {
    return (
      <div className="auth-container">
        <div className="auth-card">
          <h1>🏆 CAN 2025 Chatbot</h1>
          <p>Powered by Gemini & Azure AI</p>
          
          <form onSubmit={handleAuthSubmit} className="auth-form">
            <div className="form-group">
              <label htmlFor="username">Username</label>
              <input
                id="username"
                type="text"
                value={authForm.username}
                onChange={(e) => setAuthForm({ ...authForm, username: e.target.value })}
                placeholder="Enter username"
                required
              />
            </div>

            {authMode === 'register' && (
              <div className="form-group">
                <label htmlFor="email">Email</label>
                <input
                  id="email"
                  type="email"
                  value={authForm.email}
                  onChange={(e) => setAuthForm({ ...authForm, email: e.target.value })}
                  placeholder="Enter email"
                  required
                />
              </div>
            )}

            <div className="form-group">
              <label htmlFor="password">Password</label>
              <input
                id="password"
                type="password"
                value={authForm.password}
                onChange={(e) => setAuthForm({ ...authForm, password: e.target.value })}
                placeholder="Enter password"
                required
              />
            </div>

            <button type="submit" className="auth-btn">
              {authMode === 'login' ? 'Login' : 'Register'}
            </button>
          </form>

          <p className="auth-toggle">
            {authMode === 'login' ? 'No account? ' : 'Already registered? '}
            <button 
              type="button"
              onClick={() => setAuthMode(authMode === 'login' ? 'register' : 'login')}
              className="toggle-btn"
            >
              {authMode === 'login' ? 'Register' : 'Login'}
            </button>
          </p>

          <div className="demo-notice">
            <p>Demo mode available - use: admin / admin</p>
          </div>
        </div>
      </div>
    );
  }

  // Chat UI
  return (
    <div className="chat-container">
      {/* Header */}
      <div className="chat-header">
        <div className="header-left">
          <h1>🏆 CAN 2025 Assistant</h1>
          <p>Powered by Gemini & Azure Search</p>
        </div>
        <div className="header-right">
          <select 
            value={language} 
            onChange={(e) => setLanguage(e.target.value)}
            className="language-select"
          >
            <option value="en">English</option>
            <option value="fr">Français</option>
            <option value="ar">العربية</option>
          </select>
          <span className="user-info">User: {user?.username}</span>
          <button onClick={handleLogout} className="logout-btn">Logout</button>
        </div>
      </div>

      {/* Messages Area */}
      <div className="messages-area">
        {messages.length === 0 && (
          <div className="welcome-section">
            <h3>Welcome to CAN 2025! ⚽</h3>
            <p>Ask me anything about the Africa Cup of Nations 2025</p>
          </div>
        )}

        {messages.map((msg) => (
          <div key={msg.id} className={`message ${msg.type}`}>
            <div className="message-content">
              {msg.text}
            </div>
            {msg.sources && msg.sources.length > 0 && (
              <div className="message-sources">
                {msg.sources.map((source, idx) => (
                  <a key={idx} href={source} target="_blank" rel="noreferrer" className="source-link">
                    📌 Source
                  </a>
                ))}
              </div>
            )}
            {msg.confidence !== undefined && (
              <div className="message-confidence">
                Confidence: {Math.round(msg.confidence * 100)}%
              </div>
            )}
          </div>
        ))}

        {loading && (
          <div className="message assistant">
            <div className="message-content">
              <div className="typing-indicator">
                <span></span>
                <span></span>
                <span></span>
              </div>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Input Form */}
      <form onSubmit={handleSendMessage} className="input-form">
        <input
          type="text"
          value={inputValue}
          onChange={(e) => setInputValue(e.target.value)}
          placeholder="Ask about CAN 2025..."
          className="message-input"
          disabled={loading}
        />
        <button type="submit" className="send-btn" disabled={loading || !inputValue.trim()}>
          {loading ? '⏳' : '📤'}
        </button>
      </form>
    </div>
  );
}
