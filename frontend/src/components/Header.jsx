import { motion } from 'framer-motion';
import { Shield, Database, Zap, Sun, Moon } from 'lucide-react';

export default function Header({ theme, setTheme }) {
  const toggleTheme = () => setTheme(prev => prev === 'light' ? 'dark' : 'light');
  return (
    <header className="app-header">
      <div className="header-brand">
        <motion.div
          className="header-logo"
          whileHover={{ scale: 1.12, rotateY: 15, rotateX: -5 }}
          whileTap={{ scale: 0.9 }}
          style={{ transformStyle: 'preserve-3d' }}
        >
          JS
        </motion.div>
        <div>
          <div className="header-title">JanSeva AI</div>
          <div className="header-subtitle">CivicNavigator • Verified Government Guidance</div>
        </div>
      </div>
      <div className="header-stats">
        <motion.div
          className="stat-pill"
          whileHover={{ scale: 1.05, y: -2 }}
        >
          <Database size={13} />
          <span className="stat-value">55</span> Services & Complaints
        </motion.div>
        <motion.div
          className="stat-pill"
          whileHover={{ scale: 1.05, y: -2 }}
        >
          <Shield size={13} />
          Anti-Hallucination <span className="stat-value">Verified</span>
        </motion.div>
        <motion.button
          className="stat-pill"
          onClick={toggleTheme}
          whileHover={{ scale: 1.05, y: -2 }}
          style={{ background: 'var(--glass-bg)', cursor: 'pointer' }}
        >
          {theme === 'light' ? <Moon size={14} /> : <Sun size={14} />}
          <span className="stat-value">{theme === 'light' ? 'Dark' : 'Light'} Mode</span>
        </motion.button>
      </div>
    </header>
  );
}
