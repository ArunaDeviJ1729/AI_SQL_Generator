
import React from 'react';
import { Database, Server } from 'lucide-react';
import { StatusBadge } from '../ui/StatusBadge';
import { HealthResponse } from '../../types';

interface HeaderProps {
  health: HealthResponse | null;
  loading: boolean;
}

export const Header: React.FC<HeaderProps> = ({ health, loading }) => {
  const isHealthy = health?.status === 'healthy' || health?.status === 'ok';

  // Safely read database information
  const database = health?.database;
  const databaseHealthy =
    database?.status === 'ok' || database?.status === 'healthy';
  const databaseName = database?.database || 'ai_sql_assistant';

  return (
    <header className="sticky top-0 z-50 border-b border-slate-800/80 bg-slate-950/80 backdrop-blur-md">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">

        {/* Brand Logo & Name */}
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-brand-600 to-indigo-500 flex items-center justify-center shadow-glow">
            <Database className="w-5 h-5 text-white" />
          </div>

          <div>
            <div className="flex items-center gap-2">
              <span className="font-bold text-lg text-white tracking-tight">
                AI SQL Assistant
              </span>

              <span className="bg-brand-500/10 text-brand-400 border border-brand-500/20 text-[10px] uppercase tracking-wider font-semibold px-2 py-0.5 rounded">
                Enterprise
              </span>
            </div>

            <p className="text-xs text-slate-400">
              Natural Language to PostgreSQL Engine
            </p>
          </div>
        </div>

        {/* Backend / Database Status Indicators */}
        <div className="flex items-center gap-4">

          <div className="hidden sm:flex items-center gap-2 text-xs text-slate-400">
            <Server className="w-3.5 h-3.5 text-slate-500" />

            <span>PostgreSQL:</span>

            <span className="text-slate-200 font-mono">
              {loading
                ? 'Connecting...'
                : databaseHealthy
                  ? databaseName
                  : 'Unavailable'}
            </span>
          </div>

          <StatusBadge
            status={
              loading
                ? 'loading'
                : isHealthy
                  ? 'healthy'
                  : 'degraded'
            }
            label={
              loading
                ? 'Checking'
                : isHealthy
                  ? 'Engine Online'
                  : 'Service Degraded'
            }
          />

        </div>
      </div>
    </header>
  );
};

