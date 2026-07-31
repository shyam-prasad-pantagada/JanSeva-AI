import { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import {
  ArrowLeft, ChevronRight, IdCard, ScrollText, IndianRupee, Landmark,
  Zap, Car, HeartHandshake, HeartPulse, GraduationCap, Briefcase,
  Wheat, ShieldAlert, Scale, UserCheck, Shield, Users, Leaf,
  HardHat, Mail, Megaphone, Building2, TrainFront, Banknote, Loader2
} from 'lucide-react';
import { getCategories, sendQuery } from '../api/client';
import ResultCard from './ResultCard';

const ICON_MAP = {
  'id-card': IdCard, 'scroll-text': ScrollText, 'indian-rupee': IndianRupee,
  'landmark': Landmark, 'zap': Zap, 'car': Car, 'heart-handshake': HeartHandshake,
  'heart-pulse': HeartPulse, 'graduation-cap': GraduationCap, 'briefcase': Briefcase,
  'wheat': Wheat, 'shield-alert': ShieldAlert, 'scale': Scale, 'user-check': UserCheck,
  'shield': Shield, 'users': Users, 'leaf': Leaf, 'hard-hat': HardHat,
  'mail': Mail, 'megaphone': Megaphone, 'building-2': Building2,
  'train-front': TrainFront, 'banknote': Banknote,
};

export default function ManualMode() {
  const [tree, setTree] = useState(null);
  const [domain, setDomain] = useState(null);
  const [selectedCategory, setSelectedCategory] = useState(null);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    getCategories()
      .then((data) => { if (data.success) setTree(data.tree); })
      .catch(() => setError('Unable to load categories. Make sure the backend is running.'));
  }, []);

  const handleIssueSelect = async (slug) => {
    setLoading(true);
    try {
      const res = await sendQuery('', 'manual', slug);
      if (res.success) setResult(res);
    } catch {
      setError('Failed to load issue details.');
    } finally {
      setLoading(false);
    }
  };

  const goBack = () => {
    if (result) { setResult(null); }
    else if (selectedCategory) { setSelectedCategory(null); }
    else if (domain) { setDomain(null); }
  };

  if (error && !tree) {
    return (
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        style={{ textAlign: 'center', padding: '3rem', color: 'var(--text-muted)' }}
      >
        <p>{error}</p>
        <p style={{ fontSize: '0.83rem', marginTop: '0.5rem' }}>
          Run <code style={{ background: 'rgba(124,58,237,0.1)', padding: '2px 8px', borderRadius: '6px', color: 'var(--accent-2)' }}>
            python -m uvicorn backend.main:app --reload
          </code> to start the backend.
        </p>
      </motion.div>
    );
  }

  if (!tree) {
    return (
      <div style={{ textAlign: 'center', padding: '3rem' }}>
        <motion.div
          animate={{ rotate: 360 }}
          transition={{ repeat: Infinity, duration: 1, ease: 'linear' }}
          style={{ display: 'inline-block' }}
        >
          <Loader2 size={28} style={{ color: 'var(--accent-2)' }} />
        </motion.div>
      </div>
    );
  }

  // Show result
  if (result && result.response) {
    return (
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5, ease: [0.16, 1, 0.3, 1] }}
      >
        <button className="back-btn" onClick={goBack}>
          <ArrowLeft size={16} /> Back to categories
        </button>
        <ResultCard
          response={result.response}
          rawData={result.response.raw_data}
          intent={result.intent}
        />
      </motion.div>
    );
  }

  // Show issues for selected category
  if (domain && selectedCategory) {
    const cat = tree[domain][selectedCategory];
    if (!cat) return null;

    return (
      <motion.div
        initial={{ opacity: 0, x: 15 }}
        animate={{ opacity: 1, x: 0 }}
        transition={{ duration: 0.4 }}
      >
        <button className="back-btn" onClick={goBack}>
          <ArrowLeft size={16} /> Back
        </button>
        <h2 style={{ marginBottom: 'var(--sp-lg)', fontFamily: 'var(--font-display)' }}>
          {cat.label}
        </h2>
        <div className="issue-list">
          {cat.issues.map((issue, i) => (
            <motion.div
              key={issue.slug}
              className="issue-item"
              onClick={() => handleIssueSelect(issue.slug)}
              initial={{ opacity: 0, x: -10, rotateY: 3 }}
              animate={{ opacity: 1, x: 0, rotateY: 0 }}
              transition={{ delay: i * 0.04, type: 'spring', stiffness: 150 }}
              whileHover={{ scale: 1.01 }}
              whileTap={{ scale: 0.99 }}
              style={{ perspective: '800px' }}
            >
              <div className="issue-item-name">{issue.name}</div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
                <span className="issue-item-authority">{issue.authority}</span>
                <ChevronRight size={16} style={{ color: 'var(--text-muted)' }} />
              </div>
            </motion.div>
          ))}
        </div>
        {loading && (
          <div style={{ textAlign: 'center', padding: '2rem' }}>
            <motion.div
              animate={{ rotate: 360 }}
              transition={{ repeat: Infinity, duration: 1, ease: 'linear' }}
              style={{ display: 'inline-block' }}
            >
              <Loader2 size={24} style={{ color: 'var(--accent-2)' }} />
            </motion.div>
          </div>
        )}
      </motion.div>
    );
  }

  // Show categories for selected domain
  if (domain) {
    const categories = tree[domain];
    const categoryEntries = Object.entries(categories);

    return (
      <motion.div
        initial={{ opacity: 0, x: 15 }}
        animate={{ opacity: 1, x: 0 }}
        transition={{ duration: 0.4 }}
      >
        <button className="back-btn" onClick={goBack}>
          <ArrowLeft size={16} /> Back
        </button>
        <h2 style={{ marginBottom: 'var(--sp-lg)', fontFamily: 'var(--font-display)' }}>
          {domain === 'services' ? '🏛️ Government Services' : '📢 Complaints & Grievances'}
        </h2>
        <div className="category-grid">
          {categoryEntries.map(([key, cat], i) => {
            const IconComponent = ICON_MAP[cat.icon] || Briefcase;
            return (
              <motion.div
                key={key}
                className="category-card"
                onClick={() => setSelectedCategory(key)}
                initial={{ opacity: 0, y: 20, rotateX: 8 }}
                animate={{ opacity: 1, y: 0, rotateX: 0 }}
                transition={{ delay: i * 0.04, type: 'spring', stiffness: 120, damping: 14 }}
                whileTap={{ scale: 0.97 }}
                style={{ perspective: '800px' }}
              >
                <div
                  className="category-card-icon"
                  style={{
                    background: `${cat.color}15`,
                    color: cat.color,
                    boxShadow: `0 0 20px ${cat.color}15`,
                  }}
                >
                  <IconComponent size={20} />
                </div>
                <div className="category-card-title">{cat.label}</div>
                <div className="category-card-count">
                  {cat.issues.length} {cat.issues.length === 1 ? 'service' : 'options'}
                </div>
              </motion.div>
            );
          })}
        </div>
      </motion.div>
    );
  }

  // Domain selection
  const serviceCount = Object.values(tree.services).reduce((sum, cat) => sum + cat.issues.length, 0);
  const complaintCount = Object.values(tree.complaints).reduce((sum, cat) => sum + cat.issues.length, 0);

  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      style={{ maxWidth: '620px', margin: '0 auto', perspective: '1000px' }}
    >
      <div style={{ display: 'flex', flexDirection: 'column', gap: 'var(--sp-lg)' }}>
        <motion.div
          className="category-card"
          onClick={() => setDomain('services')}
          whileHover={{ scale: 1.02, rotateX: 2, rotateY: -2, translateZ: 10 }}
          whileTap={{ scale: 0.98 }}
          style={{
            padding: 'var(--sp-xl) var(--sp-2xl)',
            borderColor: 'rgba(52, 211, 153, 0.2)',
            background: 'linear-gradient(135deg, rgba(52, 211, 153, 0.04) 0%, rgba(6, 182, 212, 0.03) 100%)',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
            <div>
              <div className="category-card-title" style={{ fontSize: '1.15rem', color: '#34d399' }}>
                🏛️ Government Services
              </div>
              <div className="category-card-count" style={{ marginTop: '4px', fontSize: '0.88rem' }}>
                Apply for documents, registrations, connections & more
              </div>
              <div style={{ fontSize: '0.8rem', color: 'var(--color-success)', marginTop: '8px', fontWeight: 700 }}>
                {serviceCount} services available
              </div>
            </div>
            <ChevronRight size={28} style={{ color: 'var(--text-muted)' }} />
          </div>
        </motion.div>

        <motion.div
          className="category-card"
          onClick={() => setDomain('complaints')}
          whileHover={{ scale: 1.02, rotateX: 2, rotateY: -2, translateZ: 10 }}
          whileTap={{ scale: 0.98 }}
          style={{
            padding: 'var(--sp-xl) var(--sp-2xl)',
            borderColor: 'rgba(245, 158, 11, 0.2)',
            background: 'linear-gradient(135deg, rgba(245, 158, 11, 0.04) 0%, rgba(236, 72, 153, 0.03) 100%)',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
            <div>
              <div className="category-card-title" style={{ fontSize: '1.15rem', color: '#fbbf24' }}>
                📢 Complaints & Grievances
              </div>
              <div className="category-card-count" style={{ marginTop: '4px', fontSize: '0.88rem' }}>
                Report corruption, file FIR, consumer complaints & more
              </div>
              <div style={{ fontSize: '0.8rem', color: 'var(--color-warning)', marginTop: '8px', fontWeight: 700 }}>
                {complaintCount} complaint channels available
              </div>
            </div>
            <ChevronRight size={28} style={{ color: 'var(--text-muted)' }} />
          </div>
        </motion.div>
      </div>
    </motion.div>
  );
}
