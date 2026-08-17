import React, { useEffect, useState } from 'react';
import {
  Award,
  Play,
  CheckCircle2,
  XCircle,
  RefreshCw,
} from 'lucide-react';
import {
  BenchmarkQuestion,
  BenchmarkResultItem,
  BenchmarkSuiteSummary,
} from '../types';
import { fetchBenchmarkQuestions, runBenchmarkTests } from '../services/api';

export const BenchmarkPage: React.FC = () => {
  const [questions, setQuestions] = useState<BenchmarkQuestion[]>([]);
  const [categories, setCategories] = useState<string[]>([]);
  const [activeCategory, setActiveCategory] = useState<string>('all');
  const [results, setResults] = useState<BenchmarkResultItem[]>([]);
  const [summary, setSummary] = useState<BenchmarkSuiteSummary | null>(null);
  const [running, setRunning] = useState<boolean>(false);
  const [loading, setLoading] = useState<boolean>(true);



  const loadQuestions = async () => {
    setLoading(true);
    try {
      const res = await fetchBenchmarkQuestions();
      setQuestions(res.questions);
      setCategories(res.categories);
    } catch (err) {
      console.error('Failed to load benchmark questions', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadQuestions();
  }, []);

  const handleRunAll = async () => {
    setRunning(true);
    try {
      const res = await runBenchmarkTests();
      setSummary(res.summary);
      setResults(res.results);
    } catch (err: any) {
      alert(`Benchmark execution failed: ${err.message}`);
    } finally {
      setRunning(false);
    }
  };

  const handleRunSingle = async (qid: string) => {
    setRunning(true);
    try {
      const res = await runBenchmarkTests(qid);
      if (res.results.length > 0) {
        const item = res.results[0];
        setResults((prev) => {
          const filtered = prev.filter((r) => r.id !== qid);
          return [item, ...filtered];
        });
      }
    } catch (err: any) {
      alert(`Test run failed: ${err.message}`);
    } finally {
      setRunning(false);
    }
  };

  const filteredQuestions = questions.filter(
    (q) => activeCategory === 'all' || q.category.toLowerCase() === activeCategory.toLowerCase()
  );

  return (
    <div className="space-y-6">
      {/* Header Banner */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 p-6 rounded-2xl bg-gradient-to-r from-slate-900 via-indigo-950/40 to-slate-900 border border-slate-800 shadow-xl">
        <div className="flex items-center gap-4">
          <div className="w-12 h-12 rounded-xl bg-purple-600/20 border border-purple-500/30 flex items-center justify-center text-purple-400">
            <Award className="w-6 h-6" />
          </div>
          <div>
            <h1 className="text-xl font-bold text-white flex items-center gap-2">
              30-Question Evaluation & Accuracy Benchmark
              <span className="text-xs font-semibold px-2 py-0.5 rounded-full bg-purple-500/20 text-purple-300 border border-purple-500/30">
                Industry Benchmark
              </span>
            </h1>
            <p className="text-xs text-slate-400 mt-1">
              Automated testing across Filtering, Relational Joins, Aggregations, Rankings, Trends, and Security Injections.
            </p>
          </div>
        </div>

        <button
          onClick={handleRunAll}
          disabled={running}
          className="flex items-center gap-2 px-5 py-2.5 bg-gradient-to-r from-indigo-600 to-purple-600 hover:from-indigo-500 hover:to-purple-500 text-white font-bold rounded-xl text-xs transition shadow-xl shadow-indigo-600/20 self-start md:self-auto"
        >
          {running ? <RefreshCw className="w-4 h-4 animate-spin" /> : <Play className="w-4 h-4 fill-white" />}
          <span>Run All 30 Benchmark Tests</span>
        </button>
      </div>

      {/* Summary Scorecard (When Executed) */}
      {summary && (
        <div className="p-6 rounded-2xl bg-slate-900/90 border border-indigo-500/40 shadow-2xl space-y-4">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 border-b border-slate-800 pb-3">
            <h2 className="text-base font-bold text-white flex items-center gap-2">
              <CheckCircle2 className="w-5 h-5 text-emerald-400" />
              Benchmark Evaluation Scorecard
            </h2>
            <div className="text-xl font-extrabold text-transparent bg-clip-text bg-gradient-to-r from-emerald-400 to-indigo-400">
              {summary.accuracy_score_pct}% Overall Accuracy
            </div>
          </div>

          <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 text-xs">
            <div className="p-3.5 bg-slate-800/50 rounded-xl border border-slate-700">
              <span className="text-slate-400 block text-[11px]">Total Project Tests</span>
              <strong className="text-base text-white">{summary.total_tested} Questions</strong>
            </div>
            <div className="p-3.5 bg-emerald-950/30 rounded-xl border border-emerald-500/30">
              <span className="text-emerald-400 block text-[11px]">Successfully Executed</span>
              <strong className="text-base text-emerald-300">{summary.passed} Passed</strong>
            </div>
            <div className="p-3.5 bg-indigo-950/30 rounded-xl border border-indigo-500/30">
              <span className="text-indigo-400 block text-[11px]">Database Tables Tested</span>
              <strong className="text-base text-indigo-300">5 Tables (100%)</strong>
            </div>
            <div className="p-3.5 bg-slate-800/50 rounded-xl border border-slate-700">
              <span className="text-slate-400 block text-[11px]">Failed Queries</span>
              <strong className="text-base text-slate-200">{summary.failed} Failed</strong>
            </div>
          </div>

        </div>
      )}

      {/* Category Tabs */}
      <div className="flex items-center gap-2 overflow-x-auto no-scrollbar pb-1">
        <button
          onClick={() => setActiveCategory('all')}
          className={`px-3.5 py-1.5 rounded-xl text-xs font-semibold whitespace-nowrap transition border ${
            activeCategory === 'all'
              ? 'bg-indigo-600/30 border-indigo-500 text-indigo-200 shadow-sm'
              : 'bg-slate-800/40 border-slate-800 text-slate-400 hover:bg-slate-800'
          }`}
        >
          All Categories ({questions.length})
        </button>
        {categories.map((cat) => (
          <button
            key={cat}
            onClick={() => setActiveCategory(cat)}
            className={`px-3.5 py-1.5 rounded-xl text-xs font-semibold whitespace-nowrap transition border ${
              activeCategory === cat
                ? 'bg-indigo-600/30 border-indigo-500 text-indigo-200 shadow-sm'
                : 'bg-slate-800/40 border-slate-800 text-slate-400 hover:bg-slate-800'
            }`}
          >
            {cat}
          </button>
        ))}
      </div>

      {/* Questions & Results List */}
      {loading ? (
        <div className="py-16 text-center text-slate-500 text-xs">
          <RefreshCw className="w-5 h-5 animate-spin mx-auto mb-2 text-purple-400" />
          Loading benchmark questions...
        </div>
      ) : (
        <div className="space-y-3">
          {filteredQuestions.map((q) => {
            const result = results.find((r) => r.id === q.id);
            const isPassed = result?.status === 'PASS';

            return (
              <div
                key={q.id}
                className="p-5 rounded-2xl bg-slate-900/90 border border-slate-800 hover:border-slate-700 shadow-xl transition space-y-3"
              >

              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
                <div className="flex items-center gap-3">
                  <span className="px-2 py-0.5 rounded bg-slate-800 text-[10px] font-mono font-bold text-slate-400 border border-slate-700">
                    {q.id}
                  </span>
                  <span className="text-[10px] uppercase tracking-wider font-bold px-2 py-0.5 rounded bg-indigo-500/20 text-indigo-300 border border-indigo-500/30">
                    {q.category}
                  </span>
                  <h3 className="text-sm font-semibold text-white">{q.question}</h3>
                </div>

                <div className="flex items-center gap-3 self-start sm:self-auto">
                  {result && (
                    <span
                      className={`text-[10px] uppercase tracking-wider font-bold px-2.5 py-1 rounded-lg border flex items-center gap-1 ${
                        isPassed
                          ? 'bg-emerald-500/20 text-emerald-300 border-emerald-500/30'
                          : 'bg-rose-500/20 text-rose-300 border-rose-500/30'
                      }`}
                    >
                      {isPassed ? <CheckCircle2 className="w-3 h-3" /> : <XCircle className="w-3 h-3" />}
                      <span>{result.status}</span>
                    </span>
                  )}

                  <button
                    onClick={() => handleRunSingle(q.id)}
                    disabled={running}
                    className="flex items-center gap-1 px-3 py-1 bg-slate-800 hover:bg-slate-700 text-slate-300 border border-slate-700 rounded-lg text-xs font-semibold transition"
                  >
                    <Play className="w-3 h-3 text-indigo-400" />
                    <span>Run</span>
                  </button>
                </div>
              </div>

              <p className="text-xs text-slate-400">{q.description}</p>

              {/* Result Preview If Available */}
              {result && (
                <div className="pt-2 border-t border-slate-800/80 space-y-2 text-xs">
                  <div className="p-2.5 bg-slate-950/60 rounded-xl border border-slate-800/80 font-mono text-[11px] text-indigo-200 overflow-x-auto flex items-center justify-between">
                    <code>{result.sql}</code>
                    <span className="text-slate-500 text-[10px] shrink-0 ml-3">
                      ⚡ {result.execution_time_ms} ms • {result.row_count} rows
                    </span>
                  </div>
                  <p className="text-slate-400 text-xs bg-slate-800/30 p-2 rounded-lg">
                    💡 <strong>Analyst Response</strong>: {result.answer_preview}
                  </p>
                </div>
              )}
            </div>
          );
        })}
      </div>
    )}
  </div>
  );
};

