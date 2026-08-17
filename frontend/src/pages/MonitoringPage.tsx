import React, { useEffect, useState } from 'react';
import {
  Activity,
  TrendingUp,
  RefreshCw,
  ShieldCheck,
} from 'lucide-react';
import {
  ResponsiveContainer,
  AreaChart,
  Area,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
} from 'recharts';
import { MonitoringKpis, HourlyTrafficItem, AuditLogItem } from '../types';
import { fetchMonitoringMetrics, fetchAuditLogs } from '../services/api';


export const MonitoringPage: React.FC = () => {
  const [kpis, setKpis] = useState<MonitoringKpis | null>(null);
  const [traffic, setTraffic] = useState<HourlyTrafficItem[]>([]);
  const [auditLogs, setAuditLogs] = useState<AuditLogItem[]>([]);
  const [loading, setLoading] = useState<boolean>(true);

  const loadData = async () => {
    setLoading(true);
    try {
      const [metRes, audRes] = await Promise.all([
        fetchMonitoringMetrics(),
        fetchAuditLogs(),
      ]);
      setKpis(metRes.kpis);
      setTraffic(metRes.hourly_traffic);
      setAuditLogs(audRes.audit_logs);
    } catch (err) {
      console.error('Failed to load monitoring data', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  return (
    <div className="space-y-6">
      {/* Header Banner */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 p-6 rounded-2xl bg-gradient-to-r from-slate-900 via-indigo-950/40 to-slate-900 border border-slate-800 shadow-xl">
        <div className="flex items-center gap-4">
          <div className="w-12 h-12 rounded-xl bg-indigo-600/20 border border-indigo-500/30 flex items-center justify-center text-indigo-400">
            <Activity className="w-6 h-6" />
          </div>
          <div>
            <h1 className="text-xl font-bold text-white flex items-center gap-2">
              Observability & Telemetry Dashboard
              <span className="text-xs font-semibold px-2 py-0.5 rounded-full bg-emerald-500/20 text-emerald-300 border border-emerald-500/30 flex items-center gap-1">
                <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse"></span>
                Live Telemetry
              </span>
            </h1>
            <p className="text-xs text-slate-400 mt-1">
              Real-time query health, performance percentiles, security intercept counters, and token expenditure.
            </p>
          </div>
        </div>

        <button
          onClick={loadData}
          disabled={loading}
          className="flex items-center gap-2 px-4 py-2 bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 rounded-xl text-xs font-semibold transition self-start md:self-auto"
        >
          <RefreshCw className={`w-3.5 h-3.5 ${loading ? 'animate-spin' : ''}`} />
          <span>Refresh Metrics</span>
        </button>
      </div>

      {/* KPI Cards Grid */}
      <div className="grid grid-cols-2 lg:grid-cols-6 gap-4">
        <div className="p-5 rounded-2xl bg-slate-900/90 border border-slate-800 shadow-xl space-y-2">
          <span className="text-[11px] font-bold uppercase tracking-wider text-slate-400">Total Queries</span>
          <div className="text-2xl font-bold text-white">{kpis?.total_queries || 0}</div>
          <span className="text-[10px] text-emerald-400 flex items-center gap-1">
            <TrendingUp className="w-3 h-3" /> +100% active
          </span>
        </div>

        <div className="p-5 rounded-2xl bg-slate-900/90 border border-slate-800 shadow-xl space-y-2">
          <span className="text-[11px] font-bold uppercase tracking-wider text-slate-400">Success Rate</span>
          <div className="text-2xl font-bold text-emerald-400">{kpis?.success_rate_pct || 0}%</div>
          <span className="text-[10px] text-slate-500">Execution success</span>
        </div>

        <div className="p-5 rounded-2xl bg-slate-900/90 border border-slate-800 shadow-xl space-y-2">
          <span className="text-[11px] font-bold uppercase tracking-wider text-slate-400">Blocked Attacks</span>
          <div className="text-2xl font-bold text-rose-400">{kpis?.blocked_queries || 0}</div>
          <span className="text-[10px] text-rose-400/80">Security intercepted</span>
        </div>

        <div className="p-5 rounded-2xl bg-slate-900/90 border border-slate-800 shadow-xl space-y-2">
          <span className="text-[11px] font-bold uppercase tracking-wider text-slate-400">Avg DB Latency</span>
          <div className="text-2xl font-bold text-indigo-300">{kpis?.avg_latency_ms || 0} ms</div>
          <span className="text-[10px] text-slate-500">PostgreSQL engine</span>
        </div>

        <div className="p-5 rounded-2xl bg-slate-900/90 border border-slate-800 shadow-xl space-y-2">
          <span className="text-[11px] font-bold uppercase tracking-wider text-slate-400">Total Tokens</span>
          <div className="text-2xl font-bold text-purple-300">{kpis?.total_tokens_used?.toLocaleString() || 0}</div>
          <span className="text-[10px] text-purple-400/80">Groq LLM engine</span>
        </div>

        <div className="p-5 rounded-2xl bg-slate-900/90 border border-slate-800 shadow-xl space-y-2">
          <span className="text-[11px] font-bold uppercase tracking-wider text-slate-400">Estimated Cost</span>
          <div className="text-2xl font-bold text-amber-300">${kpis?.estimated_cost_usd || 0}</div>
          <span className="text-[10px] text-amber-400/80">Pennies per thousand</span>
        </div>
      </div>

      {/* Traffic & Latency Chart */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        <div className="lg:col-span-8 p-6 rounded-2xl bg-slate-900/90 border border-slate-800 shadow-xl space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="text-sm font-bold uppercase tracking-wider text-slate-300 flex items-center gap-2">
              <TrendingUp className="w-4 h-4 text-indigo-400" />
              Query Volume & Response Time
            </h2>
            <span className="text-xs text-slate-500">Hourly Distribution</span>
          </div>

          <div className="h-64 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={traffic}>
                <defs>
                  <linearGradient id="queryGrad" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#6366f1" stopOpacity={0.4} />
                    <stop offset="95%" stopColor="#6366f1" stopOpacity={0.0} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#334155" opacity={0.5} />
                <XAxis dataKey="time" stroke="#94a3b8" fontSize={11} />
                <YAxis stroke="#94a3b8" fontSize={11} />
                <Tooltip
                  contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '0.75rem', fontSize: '12px' }}
                />
                <Area type="monotone" dataKey="queries" stroke="#6366f1" strokeWidth={2} fillOpacity={1} fill="url(#queryGrad)" />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Audit Event Stream */}
        <div className="lg:col-span-4 p-6 rounded-2xl bg-slate-900/90 border border-slate-800 shadow-xl space-y-4 flex flex-col">
          <h2 className="text-sm font-bold uppercase tracking-wider text-slate-300 flex items-center gap-2">
            <ShieldCheck className="w-4 h-4 text-emerald-400" />
            Audit Events Stream
          </h2>

          <div className="space-y-3 overflow-y-auto max-h-64 pr-1 flex-1">
            {auditLogs.map((log) => (
              <div
                key={log.id}
                className="p-3 rounded-xl bg-slate-800/40 border border-slate-700/60 text-xs space-y-1"
              >
                <div className="flex items-center justify-between">
                  <span className="font-bold text-slate-200">{log.action}</span>
                  <span
                    className={`text-[9px] uppercase font-bold px-1.5 py-0.5 rounded ${
                      log.status === 'success'
                        ? 'bg-emerald-500/20 text-emerald-300'
                        : 'bg-rose-500/20 text-rose-300'
                    }`}
                  >
                    {log.category}
                  </span>
                </div>
                <p className="text-[11px] text-slate-400">{log.details}</p>
                <span className="text-[10px] text-slate-500 block pt-1">
                  Actor: {log.user}
                </span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
};
