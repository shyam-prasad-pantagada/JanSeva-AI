import { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import {
  Building, ExternalLink, ShieldCheck, Clock, FileText, ChevronDown,
  ChevronUp, AlertTriangle, Info, Globe, MapPin, CheckCircle
} from 'lucide-react';
import ConfidenceBadge from './ConfidenceBadge';
import StepGuide from './StepGuide';

export default function ResultCard({ response, rawData, intent }) {
  const [showSteps, setShowSteps] = useState(true);
  const [showDocs, setShowDocs] = useState(false);

  if (!response) return null;

  const data = rawData || {};
  const issue = data.issue_type || {};
  const dept = data.department || {};
  const portal = data.portal || {};
  const fulfillment = data.fulfillment || {};
  const steps = data.steps || [];

  // Collect all unique documents from steps
  const allDocs = new Set();
  steps.forEach(step => {
    (step.docs || []).forEach(doc => allDocs.add(doc));
  });

  const fulfillmentLabel = {
    online: '🌐 Online',
    offline: '🏢 Offline (In-Person)',
    hybrid: '🔄 Hybrid (Online + In-Person)',
  };

  const fulfillmentClass = {
    online: 'fulfillment-online',
    offline: 'fulfillment-offline',
    hybrid: 'fulfillment-hybrid',
  };

  return (
    <motion.div
      className="result-card"
      initial={{ opacity: 0, y: 16, scale: 0.98 }}
      animate={{ opacity: 1, y: 0, scale: 1 }}
      transition={{ duration: 0.4, ease: [0.34, 1.56, 0.64, 1] }}
    >
      {/* Header */}
      <div className="result-header">
        <div style={{ flex: 1 }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', flexWrap: 'wrap' }}>
            <div className="result-title">{issue.name || 'Result'}</div>
            {intent?.confidence != null && (
              <ConfidenceBadge confidence={intent.confidence} />
            )}
          </div>
          <div className="result-summary">
            {response.summary}
          </div>
        </div>
        {fulfillment.mode && (
          <div className={`fulfillment-badge ${fulfillmentClass[fulfillment.mode] || ''}`}>
            {fulfillmentLabel[fulfillment.mode] || fulfillment.mode}
          </div>
        )}
      </div>

      <div className="result-body">
        {/* Safety Alert */}
        {response.safety_note && (
          <motion.div
            className="safety-alert result-section"
            initial={{ opacity: 0, x: -8 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: 0.2 }}
          >
            <AlertTriangle size={20} style={{ flexShrink: 0, marginTop: '2px' }} />
            <div dangerouslySetInnerHTML={{ __html: response.safety_note }} />
          </motion.div>
        )}

        {/* Department */}
        {(response.department_info || dept.name) && (
          <div className="result-section">
            <div className="result-section-title">
              <Building size={16} /> Department / Authority
            </div>
            <div className="dept-badge">
              <Building size={14} />
              {response.department_info || `${dept.name} (${dept.authority_level})`}
            </div>
          </div>
        )}

        {/* Portal Link */}
        {portal.url && (
          <div className="result-section">
            <div className="result-section-title">
              <Globe size={16} /> Official Portal
            </div>
            <a
              href={portal.url}
              target="_blank"
              rel="noopener noreferrer"
              className="portal-link"
            >
              <ExternalLink size={18} style={{ color: 'var(--color-accent-primary)', flexShrink: 0 }} />
              <div>
                <div className="portal-name">{portal.name}</div>
                <div className="portal-url">{portal.url}</div>
              </div>
              <div className="portal-verified">
                <ShieldCheck size={12} />
                Verified {portal.url_verified_date}
              </div>
            </a>
            {portal.requires_login && (
              <div style={{ fontSize: '0.8rem', color: 'var(--color-text-muted)', marginTop: '0.5rem', paddingLeft: '0.5rem' }}>
                🔐 Login/registration required
              </div>
            )}
          </div>
        )}

        {/* Offline Center */}
        {fulfillment.offline_center && (
          <div className="result-section">
            <div className="result-section-title">
              <MapPin size={16} /> Offline / In-Person
            </div>
            <div style={{
              padding: 'var(--space-sm) var(--space-md)',
              background: 'rgba(139, 92, 246, 0.08)',
              border: '1px solid rgba(139, 92, 246, 0.15)',
              borderRadius: 'var(--radius-md)',
              fontSize: '0.9rem',
              color: '#a78bfa',
            }}>
              <MapPin size={14} style={{ display: 'inline', verticalAlign: 'middle', marginRight: '0.5rem' }} />
              {fulfillment.offline_center}
            </div>
          </div>
        )}

        {/* Steps */}
        {steps.length > 0 && (
          <div className="result-section">
            <button
              className="result-section-title"
              onClick={() => setShowSteps(!showSteps)}
              style={{
                cursor: 'pointer',
                background: 'none',
                border: 'none',
                width: '100%',
                textAlign: 'left',
                fontFamily: 'inherit',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
              }}
            >
              <span style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                <CheckCircle size={16} /> Step-by-Step Guide ({steps.length} steps)
              </span>
              {showSteps ? <ChevronUp size={16} /> : <ChevronDown size={16} />}
            </button>
            <AnimatePresence>
              {showSteps && (
                <motion.div
                  initial={{ height: 0, opacity: 0 }}
                  animate={{ height: 'auto', opacity: 1 }}
                  exit={{ height: 0, opacity: 0 }}
                  transition={{ duration: 0.3 }}
                  style={{ overflow: 'hidden' }}
                >
                  <StepGuide steps={steps} />
                </motion.div>
              )}
            </AnimatePresence>
          </div>
        )}

        {/* Required Documents */}
        {allDocs.size > 0 && (
          <div className="result-section">
            <button
              className="result-section-title"
              onClick={() => setShowDocs(!showDocs)}
              style={{
                cursor: 'pointer',
                background: 'none',
                border: 'none',
                width: '100%',
                textAlign: 'left',
                fontFamily: 'inherit',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
              }}
            >
              <span style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                <FileText size={16} /> Required Documents ({allDocs.size})
              </span>
              {showDocs ? <ChevronUp size={16} /> : <ChevronDown size={16} />}
            </button>
            <AnimatePresence>
              {showDocs && (
                <motion.div
                  initial={{ height: 0, opacity: 0 }}
                  animate={{ height: 'auto', opacity: 1 }}
                  exit={{ height: 0, opacity: 0 }}
                  transition={{ duration: 0.3 }}
                  style={{ overflow: 'hidden' }}
                >
                  <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.5rem', paddingTop: '0.5rem' }}>
                    {[...allDocs].map((doc, i) => (
                      <motion.span
                        key={i}
                        className="doc-chip"
                        initial={{ opacity: 0, scale: 0.9 }}
                        animate={{ opacity: 1, scale: 1 }}
                        transition={{ delay: i * 0.05 }}
                      >
                        <FileText size={12} /> {doc}
                      </motion.span>
                    ))}
                  </div>
                </motion.div>
              )}
            </AnimatePresence>
          </div>
        )}

        {/* Caveats */}
        {response.caveats && (
          <div className="caveat-box">
            <Info size={18} style={{ flexShrink: 0, marginTop: '2px' }} />
            <div>{response.caveats}</div>
          </div>
        )}

        {/* Alternatives */}
        {response.alternatives && response.alternatives.length > 0 && (
          <div className="result-section" style={{ marginTop: 'var(--space-lg)' }}>
            <div className="result-section-title">
              <Info size={16} /> Related Services
            </div>
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.5rem' }}>
              {response.alternatives.map((alt, i) => (
                <span key={i} className="doc-chip" style={{ cursor: 'default' }}>
                  {alt.name}
                </span>
              ))}
            </div>
          </div>
        )}
      </div>
    </motion.div>
  );
}
