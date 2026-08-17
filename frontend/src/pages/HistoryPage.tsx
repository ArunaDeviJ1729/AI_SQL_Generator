import React, { useEffect, useState } from 'react';
import {
  History,
  Search,
  CheckCircle2,
  AlertTriangle,
  XCircle,
  ExternalLink,
  Trash2,
  RefreshCw,
  Code2,
  Zap,
} from 'lucide-react';
import { QueryHistoryItem } from '../types';
import { fetchQueryHistory, clearQueryHistory } from '../services/api';

interface HistoryPageProps {
  onReplayQuery?: (prompt: string) => void;
}

export const HistoryPage: React.FC<HistoryPageProps> = ({ onReplayQuery }) => {
  const [history, setHistory] = useState<QueryHistoryItem[]>([]);
  const [loading, setLoading] = useState<boolean>(true);
  const [statusFilter, setStatusFilter] = useState<string>('all');
  const [searchFilter, setSearchFilter] = useState<string>('');


  const loadHistory = async () => {
    setLoading(true);
    try {
      const res = await fetchQueryHistory(statusFilter, searchFilter);
      setHistory(res.history);
    } catch (err) {
      console.error('Failed to load history', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadHistory();
  }, [statusFilter]);

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    loadHistory();
  };

  const handleClear = async () => {
    if (!confirm('Are you sure you want to clear all query history?')) return;
    await clearQueryHistory();
    await loadHistory();
  };

  return (
    <div className="space-y-6">
      {/* Header Banner */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 p-6 rounded-2xl bg-gradient-to-r from-slate-900 via-indigo-950/40 to-slate-900 border border-slate-800 shadow-xl">
        <div className="flex items-center gap-4">
          <div className="w-12 h-12 rounded-xl bg-indigo-600/20 border border-indigo-500/30 flex items-center justify-center text-indigo-400">
            <History className="w-6 h-6" />
          </div>
          <div>
            <h1 className="text-xl font-bold text-white flex items-center gap-2">
              Query History & Audit Log
              <span className="text-xs font-semibold px-2 py-0.5 rounded-full bg-indigo-500/20 text-indigo-300 border border-indigo-500/30">
                {history.length} Queries Logged
              </span>
            </h1>
            <p className="text-xs text-slate-400 mt-1">
              Persistent execution trail with latency metrics, SQL queries, row counts, and 1-click replay.
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2 self-start md:self-auto">
          <button
            onClick={loadHistory}
            className="flex items-center gap-1.5 px-3 py-2 bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 rounded-xl text-xs font-semibold transition"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${loading ? 'animate-spin' : ''}`} />
            <span>Refresh</span>
          </button>
          <button
            onClick={handleClear}
            className="flex items-center gap-1.5 px-3 py-2 bg-rose-950/30 hover:bg-rose-900/40 text-rose-300 border border-rose-500/30 rounded-xl text-xs font-semibold transition"
          >
            <Trash2 className="w-3.5 h-3.5" />
            <span>Clear History</span>
          </button>
        </div>
      </div>

      {/* Filter & Search Bar */}
      <div className="p-4 rounded-2xl bg-slate-900/80 border border-slate-800 shadow-lg flex flex-col md:flex-row items-center justify-between gap-4">
        {/* Status Filters */}
        <div className="flex items-center gap-2 w-full md:w-auto overflow-x-auto no-scrollbar">
          {[
            { id: 'all', label: 'All Queries' },
            { id: 'success', label: '✓ Successful' },
            { id: 'blocked', label: '🛑 Blocked (Security)' },
            { id: 'failed', label: '✗ Failed' },
          ].map((st) => (
            <button
              key={st.id}
              onClick={() => setStatusFilter(st.id)}
              className={`px-3 py-1.5 rounded-lg text-xs font-semibold whitespace-nowrap transition border ${
                statusFilter === st.id
                  ? 'bg-indigo-600/30 border-indigo-500 text-indigo-200 shadow-sm'
                  : 'bg-slate-800/40 border-slate-800 text-slate-400 hover:bg-slate-800'
              }`}
            >
              {st.label}
            </button>
          ))}
        </div>

        {/* Search Input */}
        <form onSubmit={handleSearch} className="relative w-full md:w-72">
          <Search className="w-3.5 h-3.5 absolute left-3 top-2.5 text-slate-500" />
          <input
            type="text"
            placeholder="Search prompt or SQL..."
            value={searchFilter}
            onChange={(e) => setSearchFilter(e.target.value)}
            className="w-full pl-9 pr-3 py-1.5 bg-slate-800/80 border border-slate-700/60 rounded-lg text-xs text-slate-200 focus:outline-none focus:border-indigo-500 transition"
          />
        </form>
      </div>

      {/* Query History Log Cards */}
      {loading ? (
        <div className="py-16 text-center text-slate-500 text-xs">
          <RefreshCw className="w-5 h-5 animate-spin mx-auto mb-2 text-indigo-400" />
          Loading query history...
        </div>
      ) : history.length === 0 ? (
        <div className="p-12 text-center text-slate-500 bg-slate-900/40 rounded-2xl border border-slate-800 text-xs">
          No queries found matching the active filter.
        </div>
      ) : (
        <div className="space-y-3">
          {history.map((item) => {
            const isSuccess = item.status === 'success';
            const isBlocked = item.status === 'blocked';

            return (
              <div
                key={item.id}
                className="p-5 rounded-2xl bg-slate-900/90 border border-slate-800 hover:border-slate-700 shadow-xl transition space-y-3"
              >
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
                  <div className="flex items-center gap-3">
                    <span
                      className={`text-xs font-bold px-2.5 py-1 rounded-lg border flex items-center gap-1.5 ${
                        isSuccess
                          ? 'bg-emerald-500/20 text-emerald-300 border-emerald-500/30'
                          : isBlocked
                          ? 'bg-rose-500/20 text-rose-300 border-rose-500/30'
                          : 'bg-amber-500/20 text-amber-300 border-amber-500/30'
                      }`}
                    >
                      {isSuccess ? (
                        <CheckCircle2 className="w-3.5 h-3.5" />
                      ) : isBlocked ? (
                        <AlertTriangle className="w-3.5 h-3.5" />
                      ) : (
                        <XCircle className="w-3.5 h-3.5" />
                      )}
                      <span className="uppercase text-[10px] tracking-wider">{item.status}</span>
                    </span>

                    <h3 className="text-sm font-semibold text-white">{item.prompt}</h3>
                  </div>

                  <div className="flex items-center gap-3 text-xs text-slate-400">
                    <span className="flex items-center gap-1">
                      <Zap className="w-3.5 h-3.5 text-indigo-400" />
                      {item.execution_time_ms} ms
                    </span>
                    <span>•</span>
                    <span>{item.row_count} rows</span>
                    <span>•</span>
                    <span className="text-[11px] text-slate-500">
                      {new Date(item.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                    </span>

                    {onReplayQuery && isSuccess && (
                      <button
                        onClick={() => onReplayQuery(item.prompt)}
                        className="flex items-center gap-1 px-2.5 py-1 rounded-lg bg-indigo-600/20 hover:bg-indigo-600/30 text-indigo-300 border border-indigo-500/30 text-xs font-semibold transition ml-2"
                      >
                        <ExternalLink className="w-3 h-3" />
                        <span>Replay</span>
                      </button>
                    )}
                  </div>
                </div>

                {/* Generated SQL Snippet */}
                <div className="p-3 bg-slate-950/60 rounded-xl border border-slate-800/80 font-mono text-xs text-slate-300 overflow-x-auto flex items-center justify-between gap-4">
                  <div className="flex items-center gap-2">
                    <Code2 className="w-4 h-4 text-indigo-400 shrink-0" />
                    <code className="text-indigo-200">{item.sql}</code>
                  </div>
                </div>

                {/* Answer Preview */}
                {item.answer && (
                  <p className="text-xs text-slate-400 bg-slate-800/30 p-2.5 rounded-lg border border-slate-800/50">
                    💡 <strong>Summary</strong>: {item.answer}
                  </p>
                )}
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
};
