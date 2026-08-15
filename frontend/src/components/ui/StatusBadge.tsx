import React from 'react';

interface StatusBadgeProps {
  status: 'healthy' | 'unhealthy' | 'degraded' | 'loading';
  label?: string;
}

export const StatusBadge: React.FC<StatusBadgeProps> = ({ status, label }) => {
  const getStyles = () => {
    switch (status) {
      case 'healthy':
        return {
          bg: 'bg-emerald-500/10 text-emerald-400 border-emerald-500/20',
          dot: 'bg-emerald-400 animate-pulse',
          text: label || 'Operational',
        };
      case 'degraded':
      case 'unhealthy':
        return {
          bg: 'bg-amber-500/10 text-amber-400 border-amber-500/20',
          dot: 'bg-amber-400',
          text: label || 'Degraded',
        };
      case 'loading':
      default:
        return {
          bg: 'bg-slate-500/10 text-slate-400 border-slate-500/20',
          dot: 'bg-slate-400 animate-ping',
          text: label || 'Checking...',
        };
    }
  };

  const style = getStyles();

  return (
    <span
      className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-medium border ${style.bg}`}
    >
      <span className={`w-2 h-2 rounded-full ${style.dot}`} />
      {style.text}
    </span>
  );
};
