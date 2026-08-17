import React, { useEffect, useState } from 'react';
import {
  Network,
  Table as TableIcon,
  Key,
  Link as LinkIcon,
  RefreshCw,
  Search,
  Eye,
  Hash,
  Database,
  Layers,
} from 'lucide-react';

import { SchemaDetailedResponse, TableSchemaDetail } from '../types';
import { fetchDetailedSchema } from '../services/api';

export const SchemaExplorerPage: React.FC = () => {
  const [schemaData, setSchemaData] = useState<SchemaDetailedResponse | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [selectedTable, setSelectedTable] = useState<TableSchemaDetail | null>(null);
  const [searchFilter, setSearchFilter] = useState<string>('');
  const [previewTable, setPreviewTable] = useState<TableSchemaDetail | null>(null);

  const loadSchema = async () => {
    setLoading(true);
    try {
      const data = await fetchDetailedSchema();
      setSchemaData(data);
      if (data.tables.length > 0) {
        setSelectedTable(data.tables[0]);
      }
    } catch (err) {
      console.error('Failed to load schema', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadSchema();
  }, []);

  const filteredTables = schemaData?.tables.filter((t) =>
    t.name.toLowerCase().includes(searchFilter.toLowerCase())
  ) || [];

  return (
    <div className="space-y-6">
      {/* Header Banner */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 p-6 rounded-2xl bg-gradient-to-r from-slate-900 via-indigo-950/40 to-slate-900 border border-slate-800 shadow-xl">
        <div className="flex items-center gap-4">
          <div className="w-12 h-12 rounded-xl bg-indigo-600/20 border border-indigo-500/30 flex items-center justify-center text-indigo-400">
            <Network className="w-6 h-6" />
          </div>
          <div>
            <h1 className="text-xl font-bold text-white flex items-center gap-2">
              Schema Explorer
              <span className="text-xs font-semibold px-2 py-0.5 rounded-full bg-indigo-500/20 text-indigo-300 border border-indigo-500/30">
                {schemaData?.database || 'PostgreSQL'}
              </span>
            </h1>
            <p className="text-xs text-slate-400 mt-1">
              Live introspection of tables, column types, primary & foreign keys, and ER relationships.
            </p>
          </div>
        </div>

        <button
          onClick={loadSchema}
          disabled={loading}
          className="flex items-center gap-2 px-4 py-2 bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 rounded-xl text-xs font-semibold transition shadow-md self-start md:self-auto"
        >
          <RefreshCw className={`w-3.5 h-3.5 text-indigo-400 ${loading ? 'animate-spin' : ''}`} />
          <span>Refresh Introspection</span>
        </button>
      </div>

      {/* Main Two-Column Layout: Tables List & Table Details */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Left Column: Tables Tree */}
        <div className="lg:col-span-4 space-y-4">
          <div className="p-4 rounded-2xl bg-slate-900/80 border border-slate-800/80 shadow-lg">
            <div className="flex items-center justify-between mb-3">
              <span className="text-xs font-bold uppercase tracking-wider text-slate-400 flex items-center gap-2">
                <Database className="w-3.5 h-3.5 text-indigo-400" />
                Discovered Tables ({filteredTables.length})
              </span>
            </div>

            {/* Search Input */}
            <div className="relative mb-3">
              <Search className="w-3.5 h-3.5 absolute left-3 top-2.5 text-slate-500" />
              <input
                type="text"
                placeholder="Search tables..."
                value={searchFilter}
                onChange={(e) => setSearchFilter(e.target.value)}
                className="w-full pl-9 pr-3 py-1.5 bg-slate-800/80 border border-slate-700/60 rounded-lg text-xs text-slate-200 focus:outline-none focus:border-indigo-500 transition"
              />
            </div>

            {/* Tables List */}
            {loading ? (
              <div className="py-12 text-center text-slate-500 text-xs">
                <RefreshCw className="w-5 h-5 animate-spin mx-auto mb-2 text-indigo-400" />
                Introspecting database structure...
              </div>
            ) : (
              <div className="space-y-1.5">
                {filteredTables.map((table) => {
                  const isSelected = selectedTable?.name === table.name;
                  return (
                    <button
                      key={table.name}
                      onClick={() => setSelectedTable(table)}
                      className={`w-full flex items-center justify-between p-3 rounded-xl text-left text-xs transition border ${
                        isSelected
                          ? 'bg-indigo-600/20 border-indigo-500/40 text-indigo-200 font-semibold shadow-sm'
                          : 'bg-slate-800/40 border-slate-800 text-slate-300 hover:bg-slate-800 hover:border-slate-700'
                      }`}
                    >
                      <div className="flex items-center gap-2.5">
                        <TableIcon className={`w-4 h-4 ${isSelected ? 'text-indigo-400' : 'text-slate-400'}`} />
                        <span className="font-mono text-xs">{table.name}</span>
                      </div>
                      <div className="flex items-center gap-2">
                        <span className="text-[11px] px-2 py-0.5 rounded bg-slate-800 text-slate-400 border border-slate-700">
                          {table.row_count} rows
                        </span>
                      </div>
                    </button>
                  );
                })}
              </div>
            )}
          </div>

          {/* Relationships Graph Card */}
          <div className="p-5 rounded-2xl bg-slate-900/80 border border-slate-800/80 shadow-lg">
            <h3 className="text-xs font-bold uppercase tracking-wider text-slate-300 flex items-center gap-2 mb-3">
              <LinkIcon className="w-3.5 h-3.5 text-emerald-400" />
              Entity Relationships ({schemaData?.relationships.length || 0})
            </h3>
            <div className="space-y-2">
              {schemaData?.relationships.map((rel, idx) => (
                <div
                  key={idx}
                  className="p-2.5 rounded-lg bg-slate-800/50 border border-slate-700/50 text-[11px] font-mono text-slate-300 flex items-center justify-between"
                >
                  <div>
                    <span className="text-indigo-300 font-semibold">{rel.from_table}</span>
                    <span className="text-slate-500">.{rel.from_column}</span>
                  </div>
                  <span className="text-emerald-400 text-xs">→</span>
                  <div>
                    <span className="text-purple-300 font-semibold">{rel.to_table}</span>
                    <span className="text-slate-500">.{rel.to_column}</span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Right Column: Selected Table Deep Inspector */}
        <div className="lg:col-span-8 space-y-6">
          {selectedTable ? (
            <div className="p-6 rounded-2xl bg-slate-900/90 border border-slate-800 shadow-xl space-y-6">
              {/* Table Top Bar */}
              <div className="flex items-center justify-between border-b border-slate-800 pb-4">
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 rounded-xl bg-indigo-500/20 border border-indigo-500/30 flex items-center justify-center text-indigo-400">
                    <TableIcon className="w-5 h-5" />
                  </div>
                  <div>
                    <h2 className="text-lg font-bold text-white font-mono">{selectedTable.name}</h2>
                    <p className="text-xs text-slate-400">
                      {selectedTable.columns.length} columns • {selectedTable.row_count} total records in database
                    </p>
                  </div>
                </div>

                <button
                  onClick={() => setPreviewTable(selectedTable)}
                  className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-indigo-600/20 text-indigo-300 border border-indigo-500/30 hover:bg-indigo-600/30 text-xs font-semibold transition"
                >
                  <Eye className="w-3.5 h-3.5" />
                  <span>Preview Data</span>
                </button>
              </div>

              {/* Columns Table */}
              <div>
                <h3 className="text-xs font-bold uppercase tracking-wider text-slate-400 flex items-center gap-2 mb-3">
                  <Layers className="w-3.5 h-3.5 text-indigo-400" />
                  Column Definitions
                </h3>
                <div className="overflow-x-auto rounded-xl border border-slate-800">
                  <table className="w-full text-left text-xs">
                    <thead className="bg-slate-800/80 text-slate-400 font-semibold border-b border-slate-700/80">
                      <tr>
                        <th className="p-3">Column Name</th>
                        <th className="p-3">Data Type</th>
                        <th className="p-3">Key Type</th>
                        <th className="p-3">Nullable</th>
                        <th className="p-3">Default</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-800 bg-slate-900/50">
                      {selectedTable.columns.map((col) => (
                        <tr key={col.name} className="hover:bg-slate-800/40 transition">
                          <td className="p-3 font-mono font-semibold text-slate-200 flex items-center gap-2">
                            {col.name}
                            {col.is_pk && (
                              <span className="px-1.5 py-0.5 rounded text-[10px] font-bold bg-amber-500/20 text-amber-300 border border-amber-500/30 flex items-center gap-1">
                                <Key className="w-2.5 h-2.5" /> PK
                              </span>
                            )}
                          </td>
                          <td className="p-3 text-slate-400 font-mono">{col.type}</td>
                          <td className="p-3">
                            {col.is_pk ? (
                              <span className="text-amber-400 font-medium">Primary Key</span>
                            ) : selectedTable.foreign_keys.some((fk) =>
                                fk.constrained_columns.includes(col.name)
                              ) ? (
                              <span className="text-emerald-400 font-medium flex items-center gap-1">
                                <LinkIcon className="w-3 h-3" /> Foreign Key
                              </span>
                            ) : (
                              <span className="text-slate-500">—</span>
                            )}
                          </td>
                          <td className="p-3">
                            {col.nullable ? (
                              <span className="text-slate-400">NULL</span>
                            ) : (
                              <span className="text-rose-400 font-medium">NOT NULL</span>
                            )}
                          </td>
                          <td className="p-3 text-slate-500 font-mono">
                            {col.default || '—'}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>

              {/* Sample Data Table Preview */}
              {selectedTable.sample_rows && selectedTable.sample_rows.length > 0 && (
                <div>
                  <h3 className="text-xs font-bold uppercase tracking-wider text-slate-400 flex items-center gap-2 mb-3">
                    <Hash className="w-3.5 h-3.5 text-emerald-400" />
                    First Records Preview (Live Sample)
                  </h3>
                  <div className="overflow-x-auto rounded-xl border border-slate-800">
                    <table className="w-full text-left text-xs font-mono">
                      <thead className="bg-slate-800/80 text-slate-400 border-b border-slate-700">
                        <tr>
                          {Object.keys(selectedTable.sample_rows[0]).map((k) => (
                            <th key={k} className="p-2.5 whitespace-nowrap">
                              {k}
                            </th>
                          ))}
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-slate-800 bg-slate-900/60">
                        {selectedTable.sample_rows.map((row, rIdx) => (
                          <tr key={rIdx} className="hover:bg-slate-800/30">
                            {Object.values(row).map((val: any, cIdx) => (
                              <td key={cIdx} className="p-2.5 text-slate-300 whitespace-nowrap">
                                {val !== null && val !== undefined ? String(val) : <span className="text-slate-600">NULL</span>}
                              </td>
                            ))}
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </div>
              )}
            </div>
          ) : (
            <div className="p-12 text-center text-slate-500 bg-slate-900/40 rounded-2xl border border-slate-800">
              Select a table from the left to inspect its schema and relationships.
            </div>
          )}
        </div>
      </div>

      {/* Preview Modal */}
      {previewTable && (
        <div className="fixed inset-0 z-50 bg-slate-950/80 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-slate-900 border border-slate-800 rounded-2xl max-w-4xl w-full p-6 shadow-2xl space-y-4 max-h-[85vh] flex flex-col">
            <div className="flex items-center justify-between border-b border-slate-800 pb-3">
              <h3 className="text-base font-bold text-white font-mono flex items-center gap-2">
                <TableIcon className="w-4 h-4 text-indigo-400" />
                Live Preview: {previewTable.name}
              </h3>
              <button
                onClick={() => setPreviewTable(null)}
                className="text-slate-400 hover:text-white text-xs px-2.5 py-1 bg-slate-800 rounded-lg"
              >
                ✕ Close
              </button>
            </div>
            <div className="overflow-auto flex-1 rounded-xl border border-slate-800">
              {previewTable.sample_rows && previewTable.sample_rows.length > 0 ? (
                <table className="w-full text-left text-xs font-mono">
                  <thead className="bg-slate-800 text-slate-300">
                    <tr>
                      {Object.keys(previewTable.sample_rows[0]).map((k) => (
                        <th key={k} className="p-3">
                          {k}
                        </th>
                      ))}
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-800">
                    {previewTable.sample_rows.map((row, i) => (
                      <tr key={i} className="hover:bg-slate-800/40">
                        {Object.values(row).map((val: any, j) => (
                          <td key={j} className="p-3 text-slate-200 whitespace-nowrap">
                            {String(val ?? 'NULL')}
                          </td>
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
              ) : (
                <div className="p-8 text-center text-slate-500 text-xs">No sample records available.</div>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
