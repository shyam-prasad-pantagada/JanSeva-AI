import { motion } from 'framer-motion';
import { MessageSquare, List } from 'lucide-react';

export default function ModeSelector({ mode, setMode }) {
  return (
    <motion.div
      className="mode-selector"
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: 0.3, duration: 0.4 }}
    >
      <button
        className={`mode-btn ${mode === 'chat' ? 'active' : ''}`}
        onClick={() => setMode('chat')}
      >
        <MessageSquare size={18} />
        AI Assistant
      </button>
      <button
        className={`mode-btn ${mode === 'manual' ? 'active' : ''}`}
        onClick={() => setMode('manual')}
      >
        <List size={18} />
        Browse Services
      </button>
    </motion.div>
  );
}
