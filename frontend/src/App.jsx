import { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Toaster } from 'react-hot-toast';
import Header from './components/Header';
import ModeSelector from './components/ModeSelector';
import ChatMode from './components/ChatMode';
import ManualMode from './components/ManualMode';
import './index.css';

function App() {
  const [mode, setMode] = useState('chat');
  const [theme, setTheme] = useState('light');

  useEffect(() => {
    document.documentElement.setAttribute('data-theme', theme);
  }, [theme]);

  return (
    <>
      <Toaster
        position="top-right"
        toastOptions={{
          style: {
            background: 'var(--glass-bg)',
            color: 'var(--text-primary)',
            border: '1px solid var(--border-medium)',
            borderRadius: '14px',
            backdropFilter: 'var(--glass-blur)',
            boxShadow: 'var(--depth-2)',
          },
        }}
      />

      {/* Floating Orbs — animated background depth */}
      <div className="orb orb-1" />
      <div className="orb orb-2" />
      <div className="orb orb-3" />

      <Header theme={theme} setTheme={setTheme} />

      <main className="app-container">
        {/* Hero */}
        <motion.section
          className="hero-section"
          initial={{ opacity: 0, y: 30 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.7, ease: [0.16, 1, 0.3, 1] }}
        >
          <motion.h1
            className="hero-title"
            initial={{ opacity: 0, y: 20, rotateX: 15 }}
            animate={{ opacity: 1, y: 0, rotateX: 0 }}
            transition={{ duration: 0.8, ease: [0.16, 1, 0.3, 1] }}
            style={{ perspective: '800px' }}
          >
            Navigate Government Services
            <br />
            <span className="highlight">with AI Precision</span>
          </motion.h1>
          <motion.p
            className="hero-description"
            initial={{ opacity: 0, y: 15 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.2, duration: 0.6 }}
          >
            JanSeva AI instantly connects you with the right department, verified portal,
            and step-by-step procedure — no more navigating government websites alone.
          </motion.p>
        </motion.section>

        {/* Mode Toggle */}
        <ModeSelector mode={mode} setMode={setMode} />

        {/* Content */}
        <AnimatePresence mode="wait">
          {mode === 'chat' ? (
            <motion.div
              key="chat"
              initial={{ opacity: 0, x: -30, rotateY: 5 }}
              animate={{ opacity: 1, x: 0, rotateY: 0 }}
              exit={{ opacity: 0, x: 30, rotateY: -5 }}
              transition={{ duration: 0.4, ease: [0.16, 1, 0.3, 1] }}
              style={{ perspective: '1200px' }}
            >
              <ChatMode />
            </motion.div>
          ) : (
            <motion.div
              key="manual"
              initial={{ opacity: 0, x: 30, rotateY: -5 }}
              animate={{ opacity: 1, x: 0, rotateY: 0 }}
              exit={{ opacity: 0, x: -30, rotateY: 5 }}
              transition={{ duration: 0.4, ease: [0.16, 1, 0.3, 1] }}
              style={{ perspective: '1200px' }}
            >
              <ManualMode />
            </motion.div>
          )}
        </AnimatePresence>
      </main>
    </>
  );
}

export default App;
