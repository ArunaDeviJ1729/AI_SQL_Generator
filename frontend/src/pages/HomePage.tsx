import React, { useState } from 'react';
import {
  Sparkles,
  Send,
  HelpCircle,
  CheckCircle2,
  Table as TableIcon,
  Search,
  Loader2,
  Copy,
  Check,
  AlertCircle,
  Database,
  Code2,
  RefreshCw,
  Clock,
  Download,
  ShieldCheck,
  ChevronDown,
  ChevronUp,
  X,
  Cpu,
  BarChart3,
} from 'lucide-react';
import { SamplePrompt, SQLQueryResponse } from '../types';
import { executeNaturalLanguageQuery, logQueryHistory } from '../services/api';
import { DataVisualizerChart } from '../components/ui/DataVisualizerChart';

const SAMPLE_PROMPTS: SamplePrompt[] = [
  {
    id: '1',
    category: 'Filtering',
    title: 'Salary Threshold',
    prompt: 'Who has salary above 25000?',
    description: 'Filters employees earning more than 25,000 across all departments.',
  },
  {
    id: '2',
    category: 'Joins',
    title: 'Multi-Condition Query',
    prompt: 'Who has salary above 24000 and is located in Chennai and works on Dynamics 365?',
    description: 'Complex 4-table join: Employees, Address, Salary, and ProjectEmployee.',
  },
  {
    id: '3',
    category: 'Joins',
    title: 'Project Date Filter',
    prompt: 'List employees and their project details where the project started in February 2025.',
    description: 'Extracts assignments for projects kickoff in Feb 2025.',
  },
  {
    id: '4',
    category: 'Aggregations',
    title: 'Extreme Salary Distribution',
    prompt: 'Which cities have employees with the highest and lowest salaries?',
    description: 'Computes city-level salary aggregates with MIN and MAX compensation.',
  },
  {
    id: '5',
    category: 'Extremes',
    title: 'Top 1 Extremes',
    prompt: 'Show the top 1 city with the highest salary and the top 1 city with the lowest salary.',
    description: 'Identifies the single highest and lowest compensation locations.',
  },
  {
    id: '6',
    category: 'Filtering',
    title: 'City Location',
    prompt: 'Who is located in Chennai?',
    description: 'Retrieves all employees residing in Chennai.',
  },
  {
    id: '7',
    category: 'Extremes',
    title: 'Highest Compensation',
    prompt: 'Who has the highest salary?',
    description: 'Finds the single highest-paid employee in the organization.',
  },
  {
    id: '8',
    category: 'Aggregations',
    title: 'City Workforce Distribution',
    prompt: 'Show the number of employees in each city',
    description: 'Counts total active employees grouped across metro cities.',
  },
  {
    id: '9',
    category: 'Filtering',
    title: 'Young Talent Demographics',
    prompt: 'Who is under 25 years old and what is their salary?',
    description: 'Queries employees under 25 with their qualifications and compensation.',
  },
  {
    id: '10',
    category: 'Aggregations',
    title: 'Age Demographics by City',
    prompt: 'What is the average age of employees in each city?',
    description: 'Computes city-level mean workforce age across all locations.',
  },
];

interface HomePageProps {
  initialPrompt?: string;
}

export const HomePage: React.FC<HomePageProps> = ({ initialPrompt }) => {
  const [selectedPrompt, setSelectedPrompt] = useState<string>(initialPrompt || '');
  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);
  const [queryResult, setQueryResult] = useState<SQLQueryResponse | null>(null);
  const [copied, setCopied] = useState<boolean>(false);
  const [tableSearch, setTableSearch] = useState<string>('');
  const [showSqlDetails, setShowSqlDetails] = useState<boolean>(true);
  const [activeCategory, setActiveCategory] = useState<string>('All');

  React.useEffect(() => {
    if (initialPrompt && initialPrompt.trim()) {
      setSelectedPrompt(initialPrompt);
      handleGenerateSql(initialPrompt);
    }
  }, [initialPrompt]);

  const handleGenerateSql = async (overridePrompt?: string) => {
    const promptToUse = (overridePrompt ?? selectedPrompt).trim();

    if (!promptToUse || loading) {
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const data = await executeNaturalLanguageQuery(promptToUse);
      setQueryResult(data);

      // Log successful query into persistent history
      await logQueryHistory({
        prompt: promptToUse,
        sql: data.generated_sql || data.sql || '',
        status: 'success',
        execution_time_ms: data.execution_time_ms || 0,
        row_count: data.result?.row_count || 0,
        data_used: data.data_used?.tables || [],
        answer: data.answer || '',
      });
    } catch (err: any) {
      console.error('SQL generation/execution error:', err);
      const errMsg =
        err.response?.data?.error?.message ||
        err.message ||
        'Failed to generate and execute SQL query. Please ensure backend is running.';
      setError(errMsg);
      setQueryResult(null);

      // Log blocked/failed query into history
      await logQueryHistory({
        prompt: promptToUse,
        sql: 'BLOCKED_BY_VALIDATOR',
        status: errMsg.toLowerCase().includes('forbidden') || errMsg.toLowerCase().includes('select') ? 'blocked' : 'failed',
        execution_time_ms: 0.5,
        row_count: 0,
        data_used: [],
        answer: errMsg,
      });
    } finally {
      setLoading(false);
    }
  };

  const handleSelectSample = (prompt: string) => {
    setSelectedPrompt(prompt);
    handleGenerateSql(prompt);
  };

  const handleCopySql = () => {
    const sqlText = queryResult?.sql || queryResult?.generated_sql;
    if (!sqlText) return;

    navigator.clipboard.writeText(sqlText);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const handleDownloadCsv = () => {
    if (!rows.length || !columns.length) return;

    const headers = columns.join(',');
    const csvRows = rows.map((row) =>
      columns
        .map((col) => {
          const val = row[col] === null || row[col] === undefined ? '' : String(row[col]);
          return `"${val.replace(/"/g, '""')}"`;
        })
        .join(',')
    );

    const csvContent = [headers, ...csvRows].join('\n');
    const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.setAttribute('href', url);
    link.setAttribute('download', `query_results_${Date.now()}.csv`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  const formatCellValue = (columnName: string, value: any): string => {
    if (value === null || value === undefined) {
      return '—';
    }

    if (
      columnName.toLowerCase().includes('salary') ||
      columnName.toLowerCase().includes('amount') ||
      columnName.toLowerCase().includes('pay')
    ) {
      const num = Number(value);
      if (!isNaN(num)) {
        return new Intl.NumberFormat('en-IN', {
          style: 'currency',
          currency: 'INR',
          maximumFractionDigits: 0,
        }).format(num);
      }
    }

    if (
      columnName.toLowerCase().includes('experience') ||
      columnName.toLowerCase().includes('exp')
    ) {
      const num = Number(value);
      if (!isNaN(num)) {
        return `${num.toFixed(1)} yrs`;
      }
    }

    return String(value);
  };

  const sqlToDisplay = queryResult?.sql || queryResult?.generated_sql;
  const resultData = queryResult?.result;
  const rows = resultData?.rows || [];
  const columns = resultData?.columns || (rows.length > 0 ? Object.keys(rows[0]) : []);

  // Filter rows if user types in search box
  const filteredRows = rows.filter((row) => {
    if (!tableSearch.trim()) return true;
    const query = tableSearch.toLowerCase();
    return Object.values(row).some((val) =>
      String(val).toLowerCase().includes(query)
    );
  });

  const executionTime =
    queryResult?.execution_time_ms ??
    resultData?.execution_time_ms ??
    0.0;

  // Helper to extract canonical table names for display at the top of the output data
  const getUsedTables = (): string[] => {
    if (queryResult?.data_used?.tables && queryResult.data_used.tables.length > 0) {
      return queryResult.data_used.tables;
    }
    const sql = queryResult?.sql || queryResult?.generated_sql || '';
    if (!sql) return [];
    const knownTables = ['employees', 'address', 'salary', 'projects', 'project_employee'];
    const found = new Set<string>();
    const sqlLower = sql.toLowerCase();
    for (const t of knownTables) {
      if (new RegExp(`\\b${t}\\b`, 'i').test(sqlLower)) {
        found.add(t);
      }
    }
    return Array.from(found);
  };

  const usedTables = getUsedTables();

  const categories = ['All', 'Filtering', 'Joins', 'Aggregations', 'Extremes'];
  const filteredPrompts = activeCategory === 'All'
    ? SAMPLE_PROMPTS
    : SAMPLE_PROMPTS.filter((p) => p.category === activeCategory);

  return (
    <div className="space-y-8 pb-16">
      {/* =====================================================
          HERO EXECUTIVE BANNER
      ====================================================== */}
      <section className="text-center space-y-4 max-w-4xl mx-auto pt-2">
        <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-gradient-to-r from-indigo-500/10 via-purple-500/10 to-pink-500/10 border border-indigo-500/30 text-indigo-300 text-xs font-semibold uppercase tracking-wider shadow-sm">
          <Sparkles className="w-3.5 h-3.5 text-indigo-400" />
          <span>Enterprise AI SQL Copilot & Analytics Studio</span>
        </div>

        <h1 className="text-3xl sm:text-5xl font-extrabold tracking-tight text-white leading-tight">
          Query Live Databases in{' '}
          <span className="text-transparent bg-clip-text bg-gradient-to-r from-indigo-400 via-purple-300 to-pink-400">
            Natural Language
          </span>
        </h1>

        <p className="text-slate-400 text-xs sm:text-sm max-w-2xl mx-auto leading-relaxed">
          Ask questions in plain English. The AI analyzes your PostgreSQL schema, synthesizes validated SQL queries, and generates executive answers, data tables, and dynamic charts.
        </p>
      </section>

      {/* =====================================================
          EXECUTIVE COMMAND PROMPT BAR
      ====================================================== */}
      <section className="max-w-4xl mx-auto">
        <form
          onSubmit={(e) => {
            e.preventDefault();
            handleGenerateSql();
          }}
          className="glass-card-glow p-3 sm:p-4 rounded-2xl shadow-2xl relative border border-white/[0.1] focus-within:border-indigo-500/80 focus-within:ring-4 focus-within:ring-indigo-500/10 transition-all duration-300"
        >
          <div className="flex flex-col sm:flex-row items-stretch gap-2.5">
            <div className="relative flex-1 flex items-center">
              <Search className="w-5 h-5 absolute left-3.5 text-slate-400 pointer-events-none" />
              <input
                type="text"
                value={selectedPrompt}
                onChange={(e) => setSelectedPrompt(e.target.value)}
                placeholder="Ask anything, e.g. 'Who has salary above 25000 and is located in Chennai?'"
                className="w-full pl-11 pr-10 py-3.5 rounded-xl bg-slate-900/90 border border-slate-700/60 text-white placeholder-slate-500 text-sm font-medium focus:outline-none focus:border-indigo-500/80 transition-all"
              />
              {selectedPrompt && (
                <button
                  type="button"
                  onClick={() => setSelectedPrompt('')}
                  className="absolute right-3 p-1 text-slate-400 hover:text-white rounded-md hover:bg-slate-800 transition"
                  title="Clear input"
                >
                  <X className="w-4 h-4" />
                </button>
              )}
            </div>

            <button
              type="submit"
              disabled={!selectedPrompt.trim() || loading}
              className="px-6 py-3.5 rounded-xl bg-gradient-to-r from-indigo-600 via-indigo-500 to-purple-600 hover:from-indigo-500 hover:to-purple-500 disabled:opacity-40 disabled:cursor-not-allowed text-white font-bold text-xs uppercase tracking-wider flex items-center justify-center gap-2 transition-all shadow-lg shadow-indigo-600/30 hover:shadow-indigo-600/50 cursor-pointer min-w-[170px]"
            >
              {loading ? (
                <>
                  <Loader2 className="w-4 h-4 animate-spin text-white" />
                  <span>Synthesizing...</span>
                </>
              ) : (
                <>
                  <Send className="w-4 h-4" />
                  <span>Execute Query</span>
                </>
              )}
            </button>
          </div>

          <div className="mt-3 px-1 flex flex-col sm:flex-row sm:items-center justify-between gap-2 text-[11px] text-slate-400">
            <span className="flex items-center gap-1.5 font-medium text-emerald-400">
              <ShieldCheck className="w-3.5 h-3.5" />
              Safety Guardrails: Strictly read-only queries with AST validation
            </span>

            <span className="text-slate-500 font-mono">
              Press <kbd className="px-1.5 py-0.5 rounded bg-slate-800 border border-slate-700 text-slate-300 font-sans">Enter</kbd> to run
            </span>
          </div>
        </form>
      </section>

      {/* =====================================================
          ERROR NOTIFICATION
      ====================================================== */}
      {error && (
        <section className="max-w-4xl mx-auto animate-fade-in">
          <div className="p-4 rounded-xl bg-rose-950/40 border border-rose-800/60 flex items-start gap-3 text-rose-200 shadow-xl">
            <AlertCircle className="w-5 h-5 text-rose-400 shrink-0 mt-0.5" />
            <div className="flex-1 space-y-1">
              <p className="font-bold text-sm text-rose-300">Query Execution Notice</p>
              <p className="text-xs text-rose-300/80 leading-relaxed font-mono">{error}</p>
            </div>
            <button
              type="button"
              onClick={() => handleGenerateSql()}
              className="px-3 py-1.5 bg-rose-900/60 hover:bg-rose-800 rounded-lg text-xs font-semibold text-white transition flex items-center gap-1.5 cursor-pointer shadow-md"
            >
              <RefreshCw className="w-3 h-3" />
              Retry
            </button>
          </div>
        </section>
      )}

      {/* =====================================================
          LOADING SKELETON
      ====================================================== */}
      {loading && (
        <section className="max-w-4xl mx-auto space-y-4 animate-pulse">
          <div className="p-6 rounded-2xl glass-panel border border-slate-800 space-y-3">
            <div className="h-4 bg-slate-800/80 rounded w-1/3" />
            <div className="h-16 bg-slate-900/90 rounded-xl border border-slate-800/80" />
          </div>
          <div className="p-6 rounded-2xl glass-panel border border-slate-800 space-y-3">
            <div className="h-4 bg-slate-800/80 rounded w-1/4" />
            <div className="h-40 bg-slate-900/90 rounded-xl border border-slate-800/80" />
          </div>
        </section>
      )}

      {/* =====================================================
          QUERY RESULTS DASHBOARD
      ====================================================== */}
      {!loading && queryResult && (
        <section className="max-w-4xl mx-auto space-y-6 animate-fade-in">

          {/* 1. EXECUTIVE AI ANSWER CARD */}
          <div className="p-6 rounded-2xl glass-card-glow border border-indigo-500/40 shadow-2xl space-y-4 relative overflow-hidden">
            <div className="flex items-center justify-between border-b border-white/[0.08] pb-3">
              <div className="flex items-center gap-2 text-sm font-bold text-indigo-300">
                <div className="p-1.5 rounded-lg bg-indigo-500/20 text-indigo-300 border border-indigo-500/30">
                  <Sparkles className="w-4 h-4" />
                </div>
                <span>Executive AI Summary</span>
              </div>
              <span className="text-[11px] px-2.5 py-0.5 rounded-full bg-emerald-500/15 text-emerald-300 border border-emerald-500/30 font-medium flex items-center gap-1">
                <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" />
                Synthesized from PostgreSQL Data
              </span>
            </div>

            <div className="p-4 rounded-xl bg-slate-950/70 border border-white/[0.06] shadow-inner">
              <p className="text-sm sm:text-base text-slate-100 font-medium leading-relaxed">
                {queryResult.answer || queryResult.explanation || 'Query executed successfully and data retrieved.'}
              </p>
            </div>

            {/* Performance telemetry chips */}
            <div className="flex flex-wrap items-center gap-3 pt-1 text-xs">
              <div className="flex items-center gap-1.5 px-3 py-1 rounded-lg bg-slate-800/60 border border-slate-700/60 text-slate-300">
                <Clock className="w-3.5 h-3.5 text-amber-400" />
                <span>Latency: <strong className="text-white font-mono">{executionTime} ms</strong></span>
              </div>

              <div className="flex items-center gap-1.5 px-3 py-1 rounded-lg bg-slate-800/60 border border-slate-700/60 text-slate-300">
                <Database className="w-3.5 h-3.5 text-emerald-400" />
                <span>Rows: <strong className="text-white font-mono">{rows.length}</strong></span>
              </div>

              <div className="flex items-center gap-1.5 px-3 py-1 rounded-lg bg-slate-800/60 border border-slate-700/60 text-slate-300">
                <Cpu className="w-3.5 h-3.5 text-indigo-400" />
                <span>Model: <strong className="text-white font-mono">{queryResult.model || 'openai/gpt-oss-120b'}</strong></span>
              </div>
            </div>
          </div>

          {/* 2. DYNAMIC CHART VISUALIZATION */}
          {rows.length > 0 && (
            <div className="p-6 rounded-2xl glass-panel border border-slate-800/90 shadow-xl space-y-4">
              <div className="flex items-center justify-between pb-2 border-b border-slate-800/80">
                <div className="flex items-center gap-2 font-bold text-sm text-white">
                  <BarChart3 className="w-4 h-4 text-purple-400" />
                  <span>Dynamic Data Visualizer</span>
                </div>
                <span className="text-[11px] text-slate-400 font-mono">
                  Auto-formatted Visuals
                </span>
              </div>

              <DataVisualizerChart
                columns={columns}
                rows={rows}
                question={selectedPrompt}
              />
            </div>
          )}

          {/* 3. INTERACTIVE SPREADSHEET DATA GRID */}
          <div className="p-6 rounded-2xl glass-panel border border-slate-800/90 shadow-xl space-y-4">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-2 border-b border-slate-800/80">
              <div className="flex flex-wrap items-center gap-2">
                <TableIcon className="w-4 h-4 text-indigo-400" />
                <h3 className="font-bold text-sm text-white">Tabular Results</h3>
                <span className="bg-indigo-500/15 text-indigo-300 text-xs font-semibold px-2.5 py-0.5 rounded-full border border-indigo-500/30">
                  {rows.length} {rows.length === 1 ? 'Record' : 'Records'}
                </span>
                {usedTables.length > 0 && (
                  <span className="text-xs font-mono font-bold text-indigo-200 bg-indigo-950/80 border border-indigo-500/50 px-2.5 py-1 rounded-lg shadow-sm flex items-center gap-1.5">
                    <Database className="w-3.5 h-3.5 text-indigo-400" />
                    (from : {usedTables.join(', ')})
                  </span>
                )}
              </div>

              <div className="flex items-center gap-2.5 self-start sm:self-auto">
                {rows.length > 1 && (
                  <div className="relative">
                    <Search className="w-3.5 h-3.5 absolute left-2.5 top-2.5 text-slate-500" />
                    <input
                      type="text"
                      placeholder="Search records..."
                      value={tableSearch}
                      onChange={(e) => setTableSearch(e.target.value)}
                      className="bg-slate-900 border border-slate-700 text-white rounded-lg pl-8 pr-3 py-1.5 text-xs focus:outline-none focus:border-indigo-500 w-44 font-medium"
                    />
                  </div>
                )}

                {rows.length > 0 && (
                  <button
                    type="button"
                    onClick={handleDownloadCsv}
                    className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-indigo-600/20 hover:bg-indigo-600/30 text-xs font-semibold text-indigo-300 transition-colors border border-indigo-500/30 cursor-pointer shadow-sm"
                  >
                    <Download className="w-3.5 h-3.5 text-indigo-400" />
                    <span>Export CSV</span>
                  </button>
                )}
              </div>
            </div>

            {rows.length === 0 ? (
              <div className="py-12 text-center text-slate-400 space-y-2">
                <TableIcon className="w-8 h-8 mx-auto text-slate-600" />
                <p className="text-sm font-medium">No records match this query.</p>
                <p className="text-xs text-slate-500">The query executed successfully but returned 0 rows.</p>
              </div>
            ) : (
              <div className="overflow-x-auto rounded-xl border border-slate-800">
                <table className="w-full text-left text-xs">
                  <thead className="bg-slate-800/90 text-slate-300 uppercase tracking-wider text-[11px] font-semibold border-b border-slate-700">
                    <tr>
                      {columns.map((col) => (
                        <th key={col} className="px-4 py-3 font-semibold whitespace-nowrap">
                          {col.replace(/_/g, ' ')}
                        </th>
                      ))}
                    </tr>
                  </thead>

                  <tbody className="divide-y divide-slate-800/60 bg-slate-900/40 font-mono">
                    {filteredRows.map((row, rIdx) => (
                      <tr key={rIdx} className="hover:bg-slate-800/50 transition-colors">
                        {columns.map((col) => (
                          <td key={col} className="px-4 py-3 text-slate-200 whitespace-nowrap text-xs">
                            {formatCellValue(col, row[col])}
                          </td>
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>

          {/* 4. SQL STUDIO INSPECTOR */}
          {sqlToDisplay && (
            <div className="p-6 rounded-2xl glass-panel border border-slate-800/90 shadow-xl space-y-3">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2 text-sm font-bold text-slate-200">
                  <Code2 className="w-4 h-4 text-indigo-400" />
                  <span>Executed SQL Query</span>
                  <span className="text-[10px] px-2 py-0.5 rounded-full bg-emerald-500/15 text-emerald-300 border border-emerald-500/30 font-semibold">
                    🛡️ Verified Read-Only
                  </span>
                </div>

                <div className="flex items-center gap-2">
                  <button
                    type="button"
                    onClick={() => setShowSqlDetails(!showSqlDetails)}
                    className="p-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-400 transition cursor-pointer"
                    title={showSqlDetails ? 'Collapse SQL' : 'Expand SQL'}
                  >
                    {showSqlDetails ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
                  </button>

                  <button
                    type="button"
                    onClick={handleCopySql}
                    className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-xs font-semibold text-slate-300 transition cursor-pointer border border-slate-700"
                  >
                    {copied ? (
                      <>
                        <Check className="w-3.5 h-3.5 text-emerald-400" />
                        <span className="text-emerald-400">Copied!</span>
                      </>
                    ) : (
                      <>
                        <Copy className="w-3.5 h-3.5" />
                        <span>Copy SQL</span>
                      </>
                    )}
                  </button>
                </div>
              </div>

              {showSqlDetails && (
                <div className="space-y-3 animate-fade-in">
                  <pre className="p-4 rounded-xl bg-slate-950/90 border border-slate-800 text-emerald-400 font-mono text-xs overflow-x-auto leading-relaxed shadow-inner">
                    <code>{sqlToDisplay}</code>
                  </pre>

                  {queryResult.explanation && (
                    <div className="p-3.5 rounded-xl bg-slate-900/60 border border-slate-800/80 text-xs text-slate-400 flex items-start gap-2">
                      <HelpCircle className="w-4 h-4 text-indigo-400 shrink-0 mt-0.5" />
                      <p className="leading-relaxed">
                        <strong className="text-slate-200 font-semibold">Execution Rationale:</strong>{' '}
                        {queryResult.explanation}
                      </p>
                    </div>
                  )}
                </div>
              )}
            </div>
          )}

        </section>
      )}

      {/* =====================================================
          SUGGESTED QUERY LIBRARY (With Category Filters)
      ====================================================== */}
      <section className="max-w-4xl mx-auto space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
          <div className="flex items-center gap-2 text-sm font-bold text-slate-200">
            <HelpCircle className="w-4 h-4 text-indigo-400" />
            <span>Recommended Analytical Prompts</span>
          </div>

          {/* Category Filter Pills */}
          <div className="flex items-center gap-1.5 overflow-x-auto no-scrollbar pb-1">
            {categories.map((cat) => (
              <button
                key={cat}
                type="button"
                onClick={() => setActiveCategory(cat)}
                className={`px-3 py-1 rounded-lg text-xs font-semibold transition whitespace-nowrap border ${
                  activeCategory === cat
                    ? 'bg-indigo-600/30 border-indigo-500 text-indigo-200'
                    : 'bg-slate-900/80 border-slate-800 text-slate-400 hover:bg-slate-800'
                }`}
              >
                {cat}
              </button>
            ))}
          </div>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3.5">
          {filteredPrompts.map((item) => (
            <button
              key={item.id}
              type="button"
              onClick={() => handleSelectSample(item.prompt)}
              className="text-left p-4 rounded-xl glass-panel glass-panel-interactive border border-slate-800 transition-all group cursor-pointer space-y-2"
            >
              <div className="flex items-center justify-between">
                <span className="text-[10px] font-bold uppercase tracking-wider px-2 py-0.5 rounded-full bg-indigo-500/15 text-indigo-300 border border-indigo-500/30">
                  {item.category}
                </span>
                <span className="text-xs font-medium text-slate-500 group-hover:text-indigo-300 transition-colors">
                  Run Query →
                </span>
              </div>

              <p className="text-sm font-semibold text-slate-200 group-hover:text-white transition-colors">
                "{item.prompt}"
              </p>

              <p className="text-xs text-slate-400 line-clamp-1">
                {item.description}
              </p>
            </button>
          ))}
        </div>
      </section>
    </div>
  );
};