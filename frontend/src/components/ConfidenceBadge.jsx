import { ShieldCheck, AlertTriangle, HelpCircle } from 'lucide-react';

export default function ConfidenceBadge({ confidence }) {
  if (confidence == null) return null;

  const pct = Math.round(confidence * 100);

  if (pct >= 80) {
    return (
      <span className="confidence-badge confidence-high">
        <ShieldCheck size={12} />
        High confidence
      </span>
    );
  }

  if (pct >= 50) {
    return (
      <span className="confidence-badge confidence-medium">
        <HelpCircle size={12} />
        Please verify
      </span>
    );
  }

  return (
    <span className="confidence-badge confidence-low">
      <AlertTriangle size={12} />
      Low confidence
    </span>
  );
}
