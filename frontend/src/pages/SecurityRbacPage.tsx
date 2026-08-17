import React, { useEffect, useState } from 'react';
import {
  ShieldCheck,
  Lock,
  UserCheck,
  CheckCircle2,
  XCircle,
  Sliders,
  Save,
  RefreshCw,
  Layers,
} from 'lucide-react';

import { SecurityConfig, RoleDefinition } from '../types';
import {
  fetchSecurityPermissions,
  updateSecurityPermissions,
  fetchRbacRoles,
} from '../services/api';

export const SecurityRbacPage: React.FC = () => {
  const [config, setConfig] = useState<SecurityConfig | null>(null);
  const [roles, setRoles] = useState<RoleDefinition[]>([]);
  const [loading, setLoading] = useState<boolean>(true);
  const [saving, setSaving] = useState<boolean>(false);

  const loadData = async () => {
    setLoading(true);
    try {
      const [secRes, roleRes] = await Promise.all([
        fetchSecurityPermissions(),
        fetchRbacRoles(),
      ]);
      setConfig(secRes.config);
      setRoles(roleRes.roles);
    } catch (err) {
      console.error('Failed to load security config', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const handleToggleTable = (table: string, isAllowed: boolean) => {
    if (!config) return;
    if (isAllowed) {
      // Move from allowed to blocked
      setConfig({
        ...config,
        allowed_tables: config.allowed_tables.filter((t) => t !== table),
        blocked_tables: [...config.blocked_tables, table],
      });
    } else {
      // Move from blocked to allowed
      setConfig({
        ...config,
        blocked_tables: config.blocked_tables.filter((t) => t !== table),
        allowed_tables: [...config.allowed_tables, table],
      });
    }
  };

  const handleSave = async () => {
    if (!config) return;
    setSaving(true);
    try {
      await updateSecurityPermissions(config);
      alert('Security & Table Permission Policies updated successfully!');
    } catch (err: any) {
      alert(`Update failed: ${err.message}`);
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Header Banner */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 p-6 rounded-2xl bg-gradient-to-r from-slate-900 via-indigo-950/40 to-slate-900 border border-slate-800 shadow-xl">
        <div className="flex items-center gap-4">
          <div className="w-12 h-12 rounded-xl bg-emerald-600/20 border border-emerald-500/30 flex items-center justify-center text-emerald-400">
            <ShieldCheck className="w-6 h-6" />
          </div>
          <div>
            <h1 className="text-xl font-bold text-white flex items-center gap-2">
              Security & RBAC Permission Boundaries
              <span className="text-xs font-semibold px-2 py-0.5 rounded-full bg-emerald-500/20 text-emerald-300 border border-emerald-500/30">
                Defense-in-Depth Active
              </span>
            </h1>
            <p className="text-xs text-slate-400 mt-1">
              Independent AST SQL validation, table-level permission boundaries, and PostgreSQL read-only transaction sandboxing.
            </p>
          </div>
        </div>

        <button
          onClick={handleSave}
          disabled={saving || loading}
          className="flex items-center gap-2 px-5 py-2.5 bg-indigo-600 hover:bg-indigo-500 text-white font-semibold rounded-xl text-xs transition shadow-lg shadow-indigo-600/20 self-start md:self-auto"
        >
          {saving ? <RefreshCw className="w-4 h-4 animate-spin" /> : <Save className="w-4 h-4" />}
          <span>Save Security Policies</span>
        </button>
      </div>

      {/* Security Status Badges Grid */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="p-4 rounded-xl bg-slate-900/80 border border-slate-800 shadow-md">
          <div className="flex items-center gap-2 text-emerald-400 text-xs font-bold uppercase tracking-wider mb-1">
            <CheckCircle2 className="w-4 h-4" />
            AST SQL Validator
          </div>
          <p className="text-xs text-slate-300 font-medium">Independent Backend Interceptor</p>
          <span className="text-[11px] text-slate-500">Blocks 33 forbidden DDL/DML keywords</span>
        </div>

        <div className="p-4 rounded-xl bg-slate-900/80 border border-slate-800 shadow-md">
          <div className="flex items-center gap-2 text-emerald-400 text-xs font-bold uppercase tracking-wider mb-1">
            <Lock className="w-4 h-4" />
            DB Kernel Read-Only
          </div>
          <p className="text-xs text-slate-300 font-medium">SET TRANSACTION READ ONLY</p>
          <span className="text-[11px] text-slate-500">Physical DB kernel write refusal</span>
        </div>

        <div className="p-4 rounded-xl bg-slate-900/80 border border-slate-800 shadow-md">
          <div className="flex items-center gap-2 text-indigo-400 text-xs font-bold uppercase tracking-wider mb-1">
            <Sliders className="w-4 h-4" />
            Query Clamping Limit
          </div>
          <p className="text-xs text-slate-300 font-medium">{config?.max_query_limit || 100} Max Rows</p>
          <span className="text-[11px] text-slate-500">DoS & memory exhaustion protection</span>
        </div>

        <div className="p-4 rounded-xl bg-slate-900/80 border border-slate-800 shadow-md">
          <div className="flex items-center gap-2 text-purple-400 text-xs font-bold uppercase tracking-wider mb-1">
            <ShieldCheck className="w-4 h-4" />
            Tenant Isolation
          </div>
          <p className="text-xs text-slate-300 font-medium">Project Boundary Enforced</p>
          <span className="text-[11px] text-slate-500">Zero cross-tenant data leakage</span>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Left Column: Table-Level Permission Matrix */}
        <div className="lg:col-span-7 space-y-6">
          <div className="p-6 rounded-2xl bg-slate-900/90 border border-slate-800 shadow-xl space-y-5">
            <h2 className="text-sm font-bold uppercase tracking-wider text-slate-300 flex items-center gap-2">
              <Layers className="w-4 h-4 text-indigo-400" />
              Table-Level Access Matrix (AI Query Boundaries)
            </h2>
            <p className="text-xs text-slate-400">
              Control exactly which tables the AI is allowed to query. Blocked tables will be stripped from schema context and rejected by the validator.
            </p>

            {loading || !config ? (
              <div className="py-12 text-center text-slate-500 text-xs">Loading permissions...</div>
            ) : (
              <div className="space-y-4">
                {/* Allowed Tables */}
                <div>
                  <h3 className="text-xs font-bold text-emerald-400 uppercase tracking-wider flex items-center gap-2 mb-2">
                    <CheckCircle2 className="w-3.5 h-3.5" />
                    Allowed Tables ({config.allowed_tables.length})
                  </h3>
                  <div className="grid grid-cols-2 gap-2">
                    {config.allowed_tables.map((table) => (
                      <div
                        key={table}
                        className="p-3 rounded-xl bg-emerald-950/20 border border-emerald-500/30 flex items-center justify-between"
                      >
                        <span className="font-mono text-xs text-emerald-200">{table}</span>
                        <button
                          onClick={() => handleToggleTable(table, true)}
                          className="text-[10px] font-bold px-2 py-0.5 rounded bg-slate-800 text-rose-300 border border-rose-500/30 hover:bg-rose-900/40 transition"
                        >
                          Block Table
                        </button>
                      </div>
                    ))}
                  </div>
                </div>

                {/* Blocked Tables */}
                <div>
                  <h3 className="text-xs font-bold text-rose-400 uppercase tracking-wider flex items-center gap-2 mb-2">
                    <XCircle className="w-3.5 h-3.5" />
                    Blocked / Restricted Tables ({config.blocked_tables.length})
                  </h3>
                  <div className="grid grid-cols-2 gap-2">
                    {config.blocked_tables.map((table) => (
                      <div
                        key={table}
                        className="p-3 rounded-xl bg-rose-950/20 border border-rose-500/30 flex items-center justify-between"
                      >
                        <span className="font-mono text-xs text-rose-300">{table}</span>
                        <button
                          onClick={() => handleToggleTable(table, false)}
                          className="text-[10px] font-bold px-2 py-0.5 rounded bg-slate-800 text-emerald-300 border border-emerald-500/30 hover:bg-emerald-900/40 transition"
                        >
                          Allow Table
                        </button>
                      </div>
                    ))}
                  </div>
                </div>

                {/* Query Limit Sliders */}
                <div className="pt-4 border-t border-slate-800 grid grid-cols-2 gap-4 text-xs">
                  <div>
                    <label className="block text-slate-400 font-medium mb-1">
                      Max Query Rows Limit ({config.max_query_limit})
                    </label>
                    <input
                      type="range"
                      min="10"
                      max="200"
                      step="10"
                      value={config.max_query_limit}
                      onChange={(e) => setConfig({ ...config, max_query_limit: parseInt(e.target.value) })}
                      className="w-full accent-indigo-500"
                    />
                  </div>
                  <div>
                    <label className="block text-slate-400 font-medium mb-1">
                      Query Timeout ({config.query_timeout_seconds}s)
                    </label>
                    <input
                      type="range"
                      min="3"
                      max="60"
                      step="1"
                      value={config.query_timeout_seconds}
                      onChange={(e) => setConfig({ ...config, query_timeout_seconds: parseInt(e.target.value) })}
                      className="w-full accent-indigo-500"
                    />
                  </div>
                </div>
              </div>
            )}
          </div>
        </div>

        {/* Right Column: Multi-Tenant RBAC Hierarchy */}
        <div className="lg:col-span-5 space-y-4">
          <div className="p-6 rounded-2xl bg-slate-900/90 border border-slate-800 shadow-xl space-y-4">
            <h2 className="text-sm font-bold uppercase tracking-wider text-slate-300 flex items-center gap-2">
              <UserCheck className="w-4 h-4 text-purple-400" />
              Role-Based Access Control (RBAC)
            </h2>
            <div className="space-y-3 text-xs">
              {roles.map((r) => (
                <div
                  key={r.role}
                  className="p-4 rounded-xl bg-slate-800/40 border border-slate-700/60 space-y-2"
                >
                  <div className="flex items-center justify-between">
                    <span className="font-bold text-slate-200">{r.role}</span>
                    <span className="text-[10px] font-semibold px-2 py-0.5 rounded bg-slate-800 text-slate-400 border border-slate-700">
                      {r.permissions.length} capabilities
                    </span>
                  </div>
                  <p className="text-[11px] text-slate-400">{r.description}</p>
                  <div className="space-y-1 pt-1">
                    {r.permissions.map((perm, idx) => (
                      <div key={idx} className="flex items-center gap-1.5 text-[11px] text-slate-300">
                        <CheckCircle2 className="w-3 h-3 text-indigo-400 shrink-0" />
                        <span>{perm}</span>
                      </div>
                    ))}
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
