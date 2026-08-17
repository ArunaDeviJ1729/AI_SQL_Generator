import React, { useEffect, useState } from 'react';
import {
  Database,
  CheckCircle2,
  AlertCircle,
  Clock,
  Plus,
  Server,
  Shield,
  Zap,
  RefreshCw,
} from 'lucide-react';

import {
  DatabaseConnectionItem,
  DatabaseConnectionForm,
  ConnectionTestResult,
} from '../types';
import { fetchConnections, testConnection, saveConnection } from '../services/api';

export const ConnectionsPage: React.FC = () => {
  const [connections, setConnections] = useState<DatabaseConnectionItem[]>([]);
  const [loading, setLoading] = useState<boolean>(true);
  const [testing, setTesting] = useState<boolean>(false);
  const [saving, setSaving] = useState<boolean>(false);
  const [testResult, setTestResult] = useState<ConnectionTestResult | null>(null);

  const [form, setForm] = useState<DatabaseConnectionForm>({
    db_type: 'postgresql',
    host: 'localhost',
    port: 5432,
    database_name: 'ai_sql_assistant',
    username: 'postgres',
    password: '',
    ssl: false,
    timeout_seconds: 5,
    project_id: 'proj_sales',
    connection_name: 'Primary PostgreSQL Database',
  });

  const loadConnections = async () => {
    setLoading(true);
    try {
      const res = await fetchConnections();
      setConnections(res.connections);
    } catch (err) {
      console.error('Failed to load connections', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadConnections();
  }, []);

  const handleTest = async (e: React.FormEvent) => {
    e.preventDefault();
    setTesting(true);
    setTestResult(null);
    try {
      const res = await testConnection(form);
      setTestResult(res);
    } catch (err: any) {
      setTestResult({
        status: 'error',
        connected: false,
        message: err.message || 'Connection test failed',
        latency_ms: 0,
        tables_found: 0,
        tables: [],
      });
    } finally {
      setTesting(false);
    }
  };

  const handleSave = async () => {
    setSaving(true);
    try {
      await saveConnection(form);
      await loadConnections();
      alert('Database connection saved successfully!');
    } catch (err: any) {
      alert(`Save failed: ${err.message}`);
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Header Banner */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 p-6 rounded-2xl bg-gradient-to-r from-slate-900 via-indigo-950/40 to-slate-900 border border-slate-800 shadow-xl">
        <div className="flex items-center gap-4">
          <div className="w-12 h-12 rounded-xl bg-indigo-600/20 border border-indigo-500/30 flex items-center justify-center text-indigo-400">
            <Database className="w-6 h-6" />
          </div>
          <div>
            <h1 className="text-xl font-bold text-white flex items-center gap-2">
              Database Connection Hub
              <span className="text-xs font-semibold px-2 py-0.5 rounded-full bg-emerald-500/20 text-emerald-300 border border-emerald-500/30 flex items-center gap-1">
                <CheckCircle2 className="w-3 h-3" /> Live & Connected
              </span>
            </h1>
            <p className="text-xs text-slate-400 mt-1">
              Configure and test your PostgreSQL database connection with live schema introspection and credential encryption.
            </p>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Left Column: Connection Form */}
        <div className="lg:col-span-7 space-y-6">
          <div className="p-6 rounded-2xl bg-slate-900/90 border border-slate-800 shadow-xl space-y-5">
            <h2 className="text-sm font-bold uppercase tracking-wider text-slate-300 flex items-center gap-2">
              <Server className="w-4 h-4 text-indigo-400" />
              Configure PostgreSQL Connection
            </h2>

            <form onSubmit={handleTest} className="space-y-4 text-xs">
              {/* Dedicated Database Engine: PostgreSQL */}
              <div className="flex items-center justify-between p-3 bg-indigo-950/30 rounded-xl border border-indigo-500/30">
                <div className="flex items-center gap-2">
                  <span className="w-2.5 h-2.5 rounded-full bg-emerald-400 animate-pulse"></span>
                  <span className="text-xs font-bold text-indigo-200">Database Engine: PostgreSQL</span>
                </div>
                <span className="text-[11px] font-mono font-semibold px-2.5 py-0.5 rounded bg-indigo-500/20 text-indigo-300 border border-indigo-500/30">
                  Standard Port: 5432
                </span>
              </div>

              {/* Connection Label */}
              <div>
                <label className="block text-slate-400 font-medium mb-1">Connection Label</label>
                <input
                  type="text"
                  value={form.connection_name}
                  onChange={(e) => setForm({ ...form, connection_name: e.target.value })}
                  className="w-full px-3 py-2 bg-slate-800 border border-slate-700 rounded-lg text-slate-200 focus:outline-none focus:border-indigo-500"
                  placeholder="e.g. Primary PostgreSQL DB"
                  required
                />
              </div>

              {/* Host & Port */}
              <div className="grid grid-cols-3 gap-3">
                <div className="col-span-2">
                  <label className="block text-slate-400 font-medium mb-1">Host / Server IP</label>
                  <input
                    type="text"
                    value={form.host}
                    onChange={(e) => setForm({ ...form, host: e.target.value })}
                    className="w-full px-3 py-2 bg-slate-800 border border-slate-700 rounded-lg text-slate-200 focus:outline-none focus:border-indigo-500"
                    placeholder="localhost"
                    required
                  />
                </div>
                <div>
                  <label className="block text-slate-400 font-medium mb-1">Port</label>
                  <input
                    type="number"
                    value={form.port}
                    onChange={(e) => setForm({ ...form, port: parseInt(e.target.value) || 5432 })}
                    className="w-full px-3 py-2 bg-slate-800 border border-slate-700 rounded-lg text-slate-200 focus:outline-none focus:border-indigo-500"
                    required
                  />
                </div>
              </div>


              {/* Database Name */}
              <div>
                <label className="block text-slate-400 font-medium mb-1">
                  {form.db_type === 'sqlite' ? 'SQLite Database File / Path' : 'Database Name'}
                </label>
                <input
                  type="text"
                  value={form.database_name}
                  onChange={(e) => setForm({ ...form, database_name: e.target.value })}
                  className="w-full px-3 py-2 bg-slate-800 border border-slate-700 rounded-lg text-slate-200 focus:outline-none focus:border-indigo-500 font-mono"
                  placeholder="ai_sql_assistant"
                  required
                />
              </div>

              {/* Username & Password */}
              {form.db_type !== 'sqlite' && (
                <div className="grid grid-cols-2 gap-3">
                  <div>
                    <label className="block text-slate-400 font-medium mb-1">Username (Read-Only Recommended)</label>
                    <input
                      type="text"
                      value={form.username}
                      onChange={(e) => setForm({ ...form, username: e.target.value })}
                      className="w-full px-3 py-2 bg-slate-800 border border-slate-700 rounded-lg text-slate-200 focus:outline-none focus:border-indigo-500"
                      required
                    />
                  </div>
                  <div>
                    <label className="block text-slate-400 font-medium mb-1">
                      Password <span className="text-slate-500 font-normal">(Auto-loaded from .env if empty)</span>
                    </label>
                    <input
                      type="password"
                      value={form.password}
                      onChange={(e) => setForm({ ...form, password: e.target.value })}
                      className="w-full px-3 py-2 bg-slate-800 border border-slate-700 rounded-lg text-slate-200 focus:outline-none focus:border-indigo-500"
                      placeholder="••••••••"
                    />
                  </div>
                </div>
              )}

              {/* SSL & Timeout */}
              <div className="flex items-center justify-between p-3 bg-slate-800/40 rounded-xl border border-slate-700/50">
                <label className="flex items-center gap-2 text-slate-300 cursor-pointer">
                  <input
                    type="checkbox"
                    checked={form.ssl}
                    onChange={(e) => setForm({ ...form, ssl: e.target.checked })}
                    className="rounded bg-slate-700 border-slate-600 text-indigo-500 focus:ring-0"
                  />
                  <span>Require SSL Encryption</span>
                </label>
                <div className="flex items-center gap-1 text-slate-400">
                  <Clock className="w-3.5 h-3.5" />
                  <span>Timeout: {form.timeout_seconds}s</span>
                </div>
              </div>

              {/* Action Buttons */}
              <div className="flex items-center gap-3 pt-2">
                <button
                  type="submit"
                  disabled={testing}
                  className="flex-1 flex items-center justify-center gap-2 py-2.5 px-4 bg-indigo-600 hover:bg-indigo-500 text-white font-semibold rounded-xl transition shadow-lg shadow-indigo-600/20"
                >
                  {testing ? (
                    <>
                      <RefreshCw className="w-4 h-4 animate-spin" />
                      <span>Testing Connection...</span>
                    </>
                  ) : (
                    <>
                      <Zap className="w-4 h-4" />
                      <span>Test Connection</span>
                    </>
                  )}
                </button>

                <button
                  type="button"
                  onClick={handleSave}
                  disabled={saving}
                  className="flex items-center gap-2 py-2.5 px-5 bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 font-semibold rounded-xl transition"
                >
                  <Plus className="w-4 h-4" />
                  <span>Save Connection</span>
                </button>
              </div>
            </form>

            {/* Test Result Live Banner */}
            {testResult && (
              <div
                className={`p-4 rounded-xl border text-xs space-y-2 ${
                  testResult.connected
                    ? 'bg-emerald-950/40 border-emerald-500/40 text-emerald-300'
                    : 'bg-rose-950/40 border-rose-500/40 text-rose-300'
                }`}
              >
                <div className="flex items-center gap-2 font-bold">
                  {testResult.connected ? (
                    <CheckCircle2 className="w-4 h-4 text-emerald-400" />
                  ) : (
                    <AlertCircle className="w-4 h-4 text-rose-400" />
                  )}
                  <span>{testResult.message}</span>
                </div>
                {testResult.connected && (
                  <div className="flex items-center gap-4 text-[11px] text-slate-300 pt-1">
                    <span>⚡ Latency: <strong>{testResult.latency_ms} ms</strong></span>
                    <span>🗂️ Discovered Tables: <strong>{testResult.tables_found}</strong> ({testResult.tables.join(', ')})</span>
                  </div>
                )}
              </div>
            )}
          </div>
        </div>

        {/* Right Column: Configured Active Database Connections */}
        <div className="lg:col-span-5 space-y-4">
          <div className="p-6 rounded-2xl bg-slate-900/90 border border-slate-800 shadow-xl space-y-4">
            <h2 className="text-sm font-bold uppercase tracking-wider text-slate-300 flex items-center gap-2">
              <Shield className="w-4 h-4 text-emerald-400" />
              Active Project Database
            </h2>

            {loading ? (
              <div className="py-12 text-center text-slate-500 text-xs">Loading connection...</div>
            ) : (
              <div className="space-y-3">
                {connections.map((conn) => (
                  <div
                    key={conn.id}
                    className="p-5 rounded-xl bg-slate-800/50 border border-slate-700/60 hover:border-slate-600 transition space-y-3"
                  >
                    <div className="flex items-center justify-between">
                      <span className="font-bold text-white text-sm">{conn.connection_name}</span>
                      <span
                        className={`text-[10px] uppercase font-bold px-2.5 py-1 rounded-full border ${
                          conn.status === 'connected'
                            ? 'bg-emerald-500/20 text-emerald-300 border-emerald-500/30'
                            : 'bg-blue-500/20 text-blue-300 border-blue-500/30'
                        }`}
                      >
                        {conn.status}
                      </span>
                    </div>

                    <div className="grid grid-cols-2 gap-3 text-xs text-slate-400 font-mono bg-slate-950/40 p-3 rounded-lg border border-slate-800">
                      <div>Engine: <span className="text-slate-200 font-semibold">{conn.db_type.toUpperCase()}</span></div>
                      <div>Host: <span className="text-slate-200">{conn.host}</span></div>
                      <div>Database: <span className="text-indigo-300 font-semibold">{conn.database_name}</span></div>
                      <div>Engine Latency: <span className="text-emerald-400 font-bold">{conn.latency_ms} ms</span></div>
                    </div>

                    <div className="flex items-center justify-between pt-2 border-t border-slate-700/50 text-xs text-slate-400">
                      <span className="truncate text-slate-300">Project: {conn.project_name}</span>
                      <span className="text-indigo-400 font-semibold">{conn.tables_count} tables online</span>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

