import { useState, useRef, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Send, Bot, User, Sparkles, Wand2 } from 'lucide-react';
import { sendQuery } from '../api/client';
import ResultCard from './ResultCard';

const SUGGESTIONS = [
  { icon: '🪪', text: 'How do I apply for a new passport?', color: '#7c3aed' },
  { icon: '📋', text: 'I want to file an RTI application', color: '#a855f7' },
  { icon: '🏠', text: 'How to pay property tax online?', color: '#ec4899' },
  { icon: '⚠️', text: 'A government officer asked for a bribe', color: '#f59e0b' },
  { icon: '💳', text: 'How to apply for a PAN card?', color: '#06b6d4' },
  { icon: '🛡️', text: 'I want to report a cyber crime', color: '#7c3aed' },
  { icon: '🏗️', text: 'How to get a building permission?', color: '#a855f7' },
  { icon: '🚗', text: 'I need a new driving license', color: '#ec4899' },
];

function TypingIndicator() {
  return (
    <div className="message message-bot">
      <div className="message-avatar bot"><Bot size={18} /></div>
      <div className="message-content">
        <div className="typing-indicator">
          <div className="typing-dot" />
          <div className="typing-dot" />
          <div className="typing-dot" />
        </div>
      </div>
    </div>
  );
}

export default function ChatMode() {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => { scrollToBottom(); }, [messages, loading]);

  const handleSend = async (text = null) => {
    const message = text || input.trim();
    if (!message || loading) return;

    setInput('');
    setMessages(prev => [...prev, { role: 'user', content: message }]);
    setLoading(true);

    try {
      const result = await sendQuery(message, 'chat');
      if (result.success && result.response) {
        setMessages(prev => [...prev, {
          role: 'bot',
          content: result.response,
          raw_data: result.response.raw_data,
          intent: result.intent,
        }]);
      } else {
        setMessages(prev => [...prev, {
          role: 'bot',
          content: { summary: result.error || "I couldn't process your request. Please try again or use the Browse Services mode." },
          error: true,
        }]);
      }
    } catch {
      setMessages(prev => [...prev, {
        role: 'bot',
        content: { summary: "Unable to reach the server. Please make sure the backend is running on http://localhost:8000" },
        error: true,
      }]);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div className="chat-container">
      <div className="chat-messages glass-card-static">
        {messages.length === 0 && !loading && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ delay: 0.15 }}
          >
            <div style={{ textAlign: 'center', padding: '2rem 1rem' }}>
              <motion.div
                initial={{ scale: 0, rotate: -180 }}
                animate={{ scale: 1, rotate: 0 }}
                transition={{ type: 'spring', stiffness: 200, damping: 15, delay: 0.1 }}
              >
                <Wand2 size={36} style={{ color: 'var(--accent-2)', marginBottom: '1rem' }} />
              </motion.div>
              <h3 style={{
                marginBottom: '0.5rem',
                fontFamily: 'var(--font-display)',
                background: 'var(--gradient-main)',
                WebkitBackgroundClip: 'text',
                WebkitTextFillColor: 'transparent',
              }}>
                Ask me anything about government services
              </h3>
              <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem', marginBottom: '1.5rem' }}>
                Describe your problem in plain language — I'll find the right department, portal, and steps.
              </p>
            </div>
            <div className="welcome-suggestions">
              {SUGGESTIONS.map((s, i) => (
                <motion.button
                  key={i}
                  className="suggestion-card"
                  onClick={() => handleSend(s.text)}
                  initial={{ opacity: 0, y: 20, rotateX: 10 }}
                  animate={{ opacity: 1, y: 0, rotateX: 0 }}
                  transition={{ delay: 0.08 * i, type: 'spring', stiffness: 150, damping: 15 }}
                  whileHover={{ scale: 1.03 }}
                  whileTap={{ scale: 0.97 }}
                  style={{ perspective: '800px' }}
                >
                  <span className="suggestion-icon">{s.icon}</span>
                  {s.text}
                </motion.button>
              ))}
            </div>
          </motion.div>
        )}

        <AnimatePresence>
          {messages.map((msg, i) => (
            <motion.div
              key={i}
              initial={{ opacity: 0, y: 16, scale: 0.96 }}
              animate={{ opacity: 1, y: 0, scale: 1 }}
              transition={{ duration: 0.4, ease: [0.34, 1.56, 0.64, 1] }}
            >
              {msg.role === 'user' ? (
                <div className="message message-user">
                  <div className="message-content">{msg.content}</div>
                  <div className="message-avatar user"><User size={16} /></div>
                </div>
              ) : (
                <div className="message message-bot">
                  <div className="message-avatar bot"><Bot size={16} /></div>
                  <div style={{ flex: 1, maxWidth: '90%' }}>
                    {msg.error ? (
                      <div className="message-content">
                        <p style={{ color: 'var(--color-danger)' }}>{msg.content.summary}</p>
                      </div>
                    ) : msg.raw_data ? (
                      <ResultCard
                        response={msg.content}
                        rawData={msg.raw_data}
                        intent={msg.intent}
                      />
                    ) : (
                      <div className="message-content">
                        <p>{msg.content.summary}</p>
                        {msg.content.portal_guidance && (
                          <div
                            style={{ marginTop: '0.75rem', fontSize: '0.88rem' }}
                            dangerouslySetInnerHTML={{ __html: msg.content.portal_guidance }}
                          />
                        )}
                      </div>
                    )}
                  </div>
                </div>
              )}
            </motion.div>
          ))}
        </AnimatePresence>

        {loading && <TypingIndicator />}
        <div ref={messagesEndRef} />
      </div>

      {/* Input Area */}
      <motion.div
        className="chat-input-area"
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.3, duration: 0.5 }}
      >
        <input
          className="chat-input"
          type="text"
          placeholder="Describe your government service need or complaint..."
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
          disabled={loading}
        />
        <motion.button
          className="chat-send-btn"
          onClick={() => handleSend()}
          disabled={!input.trim() || loading}
          whileHover={{ scale: 1.08 }}
          whileTap={{ scale: 0.9 }}
        >
          {loading ? <div className="spinner" /> : <Send size={18} />}
        </motion.button>
      </motion.div>
    </div>
  );
}
