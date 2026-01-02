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
  const API_URL = 'http://localhost:8000/api';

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
      const response = await axios.post(`${API_URL}/auth/${endpoint}/`, authForm);
      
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
      alert(error.response?.data?.error || 'Authentication failed');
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

      const assistantMessage = {
        id: Date.now() + 1,
        type: 'assistant',
        text: response.data.response,
        confidence: response.data.confidence,
        sources: response.data.sources || [],
        timestamp: new Date().toLocaleTimeString()
      };

      setMessages(prev => [...prev, assistantMessage]);
    } catch (error) {
      const errorMessage = {
        id: Date.now() + 1,
        type: 'error',
        text: error.response?.data?.error || 'Failed to get response. Please try again.',
        timestamp: new Date().toLocaleTimeString()
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setLoading(false);
    }
  };

  // Auth Form UI
  if (showAuth) {
    return (
      <div className="auth-container">
        <div className="auth-card">
          <div className="auth-header">
            <h1>🏆 CAN 2025 Assistant</h1>
            <p>Your AI-powered Africa Cup of Nations guide</p>
          </div>

          <div className="auth-toggle">
            <button
              className={`toggle-btn ${authMode === 'login' ? 'active' : ''}`}
              onClick={() => setAuthMode('login')}
            >
              Sign In
            </button>
            <button
              className={`toggle-btn ${authMode === 'register' ? 'active' : ''}`}
              onClick={() => setAuthMode('register')}
            >
              Create Account
            </button>
          </div>

          <form onSubmit={handleAuthSubmit} className="auth-form">
            {authMode === 'register' && (
              <div className="form-group">
                <label htmlFor="email">Email</label>
                <input
                  id="email"
                  type="email"
                  placeholder="your@email.com"
                  value={authForm.email}
                  onChange={(e) => setAuthForm({ ...authForm, email: e.target.value })}
                  required
                />
              </div>
            )}

            <div className="form-group">
              <label htmlFor="username">Username</label>
              <input
                id="username"
                type="text"
                placeholder="Choose a username"
                value={authForm.username}
                onChange={(e) => setAuthForm({ ...authForm, username: e.target.value })}
                required
              />
            </div>

            <div className="form-group">
              <label htmlFor="password">Password</label>
              <input
                id="password"
                type="password"
                placeholder="••••••••"
                value={authForm.password}
                onChange={(e) => setAuthForm({ ...authForm, password: e.target.value })}
                required
              />
            </div>

            <button type="submit" className="submit-btn">
              {authMode === 'login' ? 'Sign In' : 'Create Account'}
            </button>
          </form>

          <div className="auth-footer">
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
          <p>Powered by AI</p>
        </div>
        <div className="header-controls">
          <select
            value={language}
            onChange={(e) => setLanguage(e.target.value)}
            className="language-selector"
            title="Select language"
          >
            <option value="en">🇬🇧 English</option>
            <option value="fr">🇫🇷 Français</option>
            <option value="ar">🇸🇦 العربية</option>
          </select>
          <div className="user-menu">
            <span className="username">👤 {user?.username}</span>
            <button onClick={handleLogout} className="logout-btn">
              Sign Out
            </button>
          </div>
        </div>
      </div>

      {/* Messages */}
      <div className="messages-container">
        {messages.length === 0 && (
          <div className="welcome-section">
            <div className="welcome-icon">🎯</div>
            <h2>Welcome to CAN 2025!</h2>
            <p>Ask me about teams, matches, standings, or any football questions.</p>
            <div className="suggested-questions">
              <button
                onClick={() => {
                  setInputValue('Who are the favorites?');
                  setMessages(prev => [...prev, {
                    id: Date.now(),
                    type: 'user',
                    text: 'Who are the favorites?'
                  }]);
                }}
                className="suggestion-btn"
              >
                Who are the favorites?
              </button>
              <button
                onClick={() => {
                  setInputValue('Tell me about the teams');
                  setMessages(prev => [...prev, {
                    id: Date.now(),
                    type: 'user',
                    text: 'Tell me about the teams'
                  }]);
                }}
                className="suggestion-btn"
              >
                Tell me about the teams
              </button>
              <button
                onClick={() => {
                  setInputValue('What is the tournament schedule?');
                  setMessages(prev => [...prev, {
                    id: Date.now(),
                    type: 'user',
                    text: 'What is the tournament schedule?'
                  }]);
                }}
                className="suggestion-btn"
              >
                Tournament schedule
              </button>
            </div>
          </div>
        )}

        {messages.map((msg) => (
          <div key={msg.id} className={`message ${msg.type}`}>
            {msg.type === 'user' && (
              <div className="message-content">
                <div className="message-text">{msg.text}</div>
                {msg.timestamp && <span className="message-time">{msg.timestamp}</span>}
              </div>
            )}

            {msg.type === 'assistant' && (
              <div className="message-content">
                <div className="message-text">{msg.text}</div>
                <div className="message-meta">
                  <span className="confidence">
                    ✓ Confidence: {(msg.confidence * 100).toFixed(0)}%
                  </span>
                  {msg.timestamp && <span className="message-time">{msg.timestamp}</span>}
                </div>
                {msg.sources && msg.sources.length > 0 && (
                  <div className="sources">
                    <strong>Sources:</strong>
                    {msg.sources.map((src, idx) => (
                      <a key={idx} href={src.url} target="_blank" rel="noopener noreferrer">
                        {src.title}
                      </a>
                    ))}
                  </div>
                )}
              </div>
            )}

            {msg.type === 'system' && (
              <div className="message-content system">
                <div className="message-text">{msg.text}</div>
              </div>
            )}

            {msg.type === 'error' && (
              <div className="message-content error">
                <div className="message-text">⚠️ {msg.text}</div>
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
      }, {
        headers: { 'Content-Type': 'application/json' }
      })

      const { response, conversation_id, sources: newSources, confidence } = res.data
      setConversationId(conversation_id)
      setSources(newSources || [])
      
      const assistantMsg = {
        role: 'assistant',
        content: response,
        confidence,
        sources: newSources || []
      }
      setMessages((m) => [...m, assistantMsg])
    } catch (err) {
      const errorMsg = err.response?.data?.error || err.response?.data?.detail || 'Failed to get response.'
      setError(errorMsg)
      setMessages((m) => [...m, {
        role: 'assistant',
        content: `Error: ${errorMsg}`,
        confidence: 0
      }])
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="chat-container" style={{ background: theme.background, color: theme.text }}>
      <header className="chat-header" style={{ background: theme.accent }}>
        <div className="header-title">
          <h2>🏆 CAN 2025 Assistant</h2>
          <p style={{ margin: 0, fontSize: '0.9em', opacity: 0.9 }}>Powered by Azure OpenAI</p>
        </div>
        <select 
          value={language} 
          onChange={(e) => setLanguage(e.target.value)}
          className="language-select"
          style={{ padding: '8px', borderRadius: '4px', border: 'none', cursor: 'pointer' }}
        >
          <option value="en">English</option>
          <option value="fr">Français</option>
          <option value="ar">العربية</option>
        </select>
      </header>

      <main className="chat-main">
        {messages.length === 0 && (
          <div className="welcome-section">
            <h3 style={{ marginTop: 0 }}>Welcome to CAN 2025!</h3>
            <p>Ask me anything about the Africa Cup of Nations 2025</p>
            <div className="quick-questions">
              {QUICK_QUESTIONS.map((q, i) => (
                <button
                  key={i}
                  className="quick-btn"
                  onClick={() => send(q)}
                  style={{
                    background: theme.gold,
                    color: '#000',
                    border: 'none',
                    padding: '10px 16px',
                    borderRadius: '20px',
                    cursor: 'pointer',
                    margin: '8px',
                    fontWeight: 'bold',
                  }}
                >
                  {q}
                </button>
              ))}
            </div>
          </div>
        )}

        {messages.map((m, idx) => (
          <div key={idx} className={`msg ${m.role}`} style={{
            marginBottom: '12px',
            textAlign: m.role === 'user' ? 'right' : 'left'
          }}>
            <div className="msg-content" style={{
              display: 'inline-block',
              padding: '10px 14px',
              borderRadius: '8px',
              background: m.role === 'user' ? theme.gold : 'rgba(255,255,255,0.1)',
              color: m.role === 'user' ? '#000' : theme.text,
              maxWidth: '80%',
              wordWrap: 'break-word',
              textAlign: 'left'
            }}>
              {m.content}
            </div>
            {m.confidence !== undefined && (
              <div className="confidence" style={{ fontSize: '0.85em', marginTop: '4px', opacity: 0.8 }}>
                Confidence: {Math.round(m.confidence * 100)}%
              </div>
            )}
            {m.sources && m.sources.length > 0 && (
              <div className="msg-sources" style={{ fontSize: '0.85em', marginTop: '8px', opacity: 0.9 }}>
                {m.sources.map((s, i) => (
                  <div key={i} style={{ marginTop: '4px' }}>
                    📌 <a href={s.source} target="_blank" rel="noreferrer" style={{ color: theme.gold }}>
                      {s.title || 'Source'}
                    </a>
                  </div>
                ))}
              </div>
            )}
          </div>
        ))}
        
        {loading && (
          <div style={{ textAlign: 'center', padding: '16px', opacity: 0.7 }}>
            <div style={{ display: 'inline-block', animation: 'spin 1s linear infinite' }}>⏳</div>
            <p>Thinking...</p>
          </div>
        )}

        {error && (
          <div style={{
            background: '#d32f2f',
            padding: '12px',
            borderRadius: '4px',
            marginBottom: '12px'
          }}>
            ⚠️ {error}
          </div>
        )}

        <div ref={messagesEndRef} />
      </main>

      <footer className="chat-footer" style={{
        display: 'flex',
        gap: '8px',
        padding: '12px',
        background: 'rgba(0,0,0,0.1)',
        borderTop: `1px solid ${theme.gold}`
      }}>
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyPress={(e) => e.key === 'Enter' && send()}
          placeholder="Ask about CAN 2025..."
          disabled={loading}
          style={{
            flex: 1,
            padding: '10px',
            borderRadius: '4px',
            border: 'none',
            fontSize: '1em'
          }}
        />
        <button
          onClick={() => send()}
          disabled={loading || !input.trim()}
          style={{
            padding: '10px 20px',
            background: theme.gold,
            color: '#000',
            border: 'none',
            borderRadius: '4px',
            cursor: loading ? 'not-allowed' : 'pointer',
            fontWeight: 'bold',
            opacity: loading ? 0.5 : 1
          }}
        >
          {loading ? '...' : 'Send'}
        </button>
      </footer>
    </div>
  )
}
