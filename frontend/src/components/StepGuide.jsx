import { motion } from 'framer-motion';
import { Clock, FileText } from 'lucide-react';

export default function StepGuide({ steps }) {
  if (!steps || steps.length === 0) return null;

  return (
    <div className="steps-guide">
      {steps.map((step, i) => (
        <motion.div
          key={i}
          className="step-item"
          initial={{ opacity: 0, x: -12, rotateY: 5 }}
          animate={{ opacity: 1, x: 0, rotateY: 0 }}
          transition={{ delay: i * 0.08, type: 'spring', stiffness: 120, damping: 14 }}
          style={{ perspective: '800px' }}
        >
          <div style={{ position: 'relative' }}>
            <div className="step-number">{step.n || i + 1}</div>
            {i < steps.length - 1 && <div className="step-connector" />}
          </div>
          <div className="step-content">
            <div className="step-text">{step.text}</div>
            <div className="step-meta">
              {step.time && (
                <span className="step-time-badge">
                  <Clock size={11} /> {step.time}
                </span>
              )}
              {(step.docs || []).map((doc, j) => (
                <motion.span
                  key={j}
                  className="doc-chip"
                  initial={{ opacity: 0, scale: 0.8 }}
                  animate={{ opacity: 1, scale: 1 }}
                  transition={{ delay: i * 0.08 + j * 0.04 }}
                  whileHover={{ scale: 1.05, y: -2 }}
                >
                  <FileText size={11} /> {doc}
                </motion.span>
              ))}
            </div>
          </div>
        </motion.div>
      ))}
    </div>
  );
}
