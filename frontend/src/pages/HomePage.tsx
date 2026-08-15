import React, { useState } from 'react';
import {
  Sparkles,
  Send,
  Layers,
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
} from 'lucide-react';
import { SamplePrompt, SQLQueryResponse } from '../types';
import { executeNaturalLanguageQuery } from '../services/api';

const SAMPLE_PROMPTS: SamplePrompt[] = [
  {
    id: '1',
    category: 'Filtering',
    title: 'Salary Threshold',
    prompt: 'Who has salary above 25000?',
    description:
      'Filters employees earning more than 25,000 across all departments.',
  },
  {
    id: '2',
    category: 'Joins',
    title: 'Multi-Condition Query',
    prompt:
      'Who has salary above 24000 and is located in Chennai and works on Dynamics 365?',
    description:
      'Complex 4-table join: Employees, Address, Salary, and ProjectEmployee.',
  },
  {
    id: '3',
    category: 'Joins',
    title: 'Project Date Filter',
    prompt:
      'List employees and their project details where the project started in February 2025.',
    description:
      'Extracts assignments for projects kickoff in Feb 2025.',
  },
  {
    id: '4',
    category: 'Aggregations',
    title: 'Extreme Salary Distribution',
    prompt:
      'Which cities have employees with the highest and lowest salaries?',
    description:
      'Computes city-level salary aggregates with MIN and MAX compensation.',
  },
  {
    id: '5',
    category: 'Sorting',
    title: 'Top 1 Extremes',
    prompt:
      'Show the top 1 city with the highest salary and the top 1 city with the lowest salary.',
    description:
      'Identifies the single highest and lowest compensation locations.',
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
    category: 'Sorting',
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
];

const TABLES_SCHEMA = [
  {
    name: 'Employees',
    columns:
      'emp_id, name, date_of_birth, qualification, experience, mobile_no',
  },
  {
    name: 'Address',
    columns: 'address_id, emp_id, city, state, country',
  },
  {
    name: 'Salary',
    columns: 'salary_id, emp_id, salary_amount, from_date, to_date',
  },
  {
    name: 'Projects',
    columns: 'project_id, project_name, from_date, to_date',
  },
  {
    name: 'ProjectEmployee',
    columns:
      'project_employee_id, project_id, emp_id, from_date, to_date',
  },
];

export const HomePage: React.FC = () => {
  const [selectedPrompt, setSelectedPrompt] = useState<string>('');
  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);
  const [queryResult, setQueryResult] = useState<SQLQueryResponse | null>(null);
  const [copied, setCopied] = useState<boolean>(false);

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
    } catch (err: any) {
      console.error('SQL generation/execution error:', err);

      setError(
        err.response?.data?.error?.message ||
        err.message ||
        'Failed to generate and execute SQL query. Please ensure backend is running.'
      );

      setQueryResult(null);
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

    if (!sqlText) {
      return;
    }

    navigator.clipboard.writeText(sqlText);

    setCopied(true);

    setTimeout(() => {
      setCopied(false);
    }, 2000);
  };

  const formatCellValue = (
    columnName: string,
    value: any
  ): string => {
    if (value === null || value === undefined) {
      return '—';
    }

    if (
      columnName.toLowerCase().includes('salary') ||
      columnName.toLowerCase().includes('amount')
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

  const sqlToDisplay =
    queryResult?.sql || queryResult?.generated_sql;

  const resultData = queryResult?.result;

  const rows = resultData?.rows || [];

  const columns =
    resultData?.columns ||
    (rows.length > 0 ? Object.keys(rows[0]) : []);

  /**
   * Generate a human-readable explanation
   * based on the question and returned database results.
   */
  const generateExplanation = (): string => {
    if (!queryResult) {
      return '';
    }

    if (rows.length === 0) {
      return 'No matching records were found for this question.';
    }

    const question = selectedPrompt.toLowerCase();

    /*
     * ---------------------------------------------------------
     * CASE 1:
     * Highest and lowest salary by city
     * ---------------------------------------------------------
     */

    if (
      question.includes('highest') &&
      question.includes('lowest') &&
      question.includes('salary') &&
      question.includes('cities')
    ) {
      const cityColumn = columns.find((column) => {
        const name = column.toLowerCase();

        return (
          name === 'city' ||
          name.includes('city')
        );
      });

      const salaryColumn = columns.find((column) => {
        const name = column.toLowerCase();

        return (
          name.includes('salary') ||
          name.includes('salary_amount') ||
          name.includes('amount') ||
          name.includes('highest_salary') ||
          name.includes('lowest_salary')
        );
      });

      if (cityColumn && salaryColumn) {
        const validRows = rows.filter((row) => {
          const value = Number(row[salaryColumn]);

          return !isNaN(value);
        });

        if (validRows.length > 0) {
          const sortedRows = [...validRows].sort(
            (a, b) =>
              Number(b[salaryColumn]) -
              Number(a[salaryColumn])
          );

          const highest = sortedRows[0];
          const lowest =
            sortedRows[sortedRows.length - 1];

          const highestCity =
            highest[cityColumn];

          const lowestCity =
            lowest[cityColumn];

          const highestSalary =
            highest[salaryColumn];

          const lowestSalary =
            lowest[salaryColumn];

          return `${highestCity} has the highest salary at ${formatCellValue(
            salaryColumn,
            highestSalary
          )}, while ${lowestCity} has the lowest salary at ${formatCellValue(
            salaryColumn,
            lowestSalary
          )}, based on the returned employee salary data.`;
        }
      }

      /*
       * Handles results where backend returns
       * separate highest_salary and lowest_salary columns.
       */

      const highestCityColumn = columns.find((column) =>
        column.toLowerCase().includes('highest_city')
      );

      const lowestCityColumn = columns.find((column) =>
        column.toLowerCase().includes('lowest_city')
      );

      const highestSalaryColumn = columns.find((column) =>
        column.toLowerCase().includes('highest_salary')
      );

      const lowestSalaryColumn = columns.find((column) =>
        column.toLowerCase().includes('lowest_salary')
      );

      if (
        highestCityColumn &&
        lowestCityColumn
      ) {
        const firstRow = rows[0];

        const highestCity =
          firstRow[highestCityColumn];

        const lowestCity =
          firstRow[lowestCityColumn];

        let explanation = `${highestCity} has the highest salary, while ${lowestCity} has the lowest salary based on the returned data.`;

        if (
          highestSalaryColumn &&
          lowestSalaryColumn
        ) {
          explanation = `${highestCity} has the highest salary at ${formatCellValue(
            highestSalaryColumn,
            firstRow[highestSalaryColumn]
          )}, while ${lowestCity} has the lowest salary at ${formatCellValue(
            lowestSalaryColumn,
            firstRow[lowestSalaryColumn]
          )}, based on the returned data.`;
        }

        return explanation;
      }
    }

    /*
     * ---------------------------------------------------------
     * CASE 2:
     * Salary above a specific amount
     * ---------------------------------------------------------
     */

    if (
      question.includes('salary above') ||
      question.includes('salary greater than') ||
      question.includes('salary over')
    ) {
      return `The query found ${rows.length} ${rows.length === 1 ? 'employee' : 'employees'
        } matching the requested salary condition. The results table shows the employees who satisfy the condition.`;
    }

    /*
     * ---------------------------------------------------------
     * CASE 3:
     * Project questions
     * ---------------------------------------------------------
     */

    if (
      question.includes('project') &&
      question.includes('employees')
    ) {
      return `The query returned ${rows.length} ${rows.length === 1 ? 'employee project assignment' : 'employee project assignments'
        } matching the requested project conditions. The results include the employee and project details retrieved from the database.`;
    }

    /*
     * ---------------------------------------------------------
     * CASE 4:
     * City questions
     * ---------------------------------------------------------
     */

    if (question.includes('city')) {
      return `The query successfully found ${rows.length} ${rows.length === 1 ? 'matching record' : 'matching records'
        } related to the requested city information.`;
    }

    /*
     * ---------------------------------------------------------
     * CASE 5:
     * Generic fallback explanation
     * ---------------------------------------------------------
     */

    return `The query executed successfully and returned ${rows.length} ${rows.length === 1 ? 'record' : 'records'
      } based on your question. The table below shows the matching data retrieved from the PostgreSQL database.`;
  };

  return (
    <div className="space-y-10 pb-16">

      {/* =====================================================
          HERO SECTION
      ====================================================== */}

      <section className="text-center space-y-4 max-w-3xl mx-auto pt-4">

        <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-brand-500/10 border border-brand-500/20 text-brand-400 text-xs font-semibold uppercase tracking-wider">
          <Sparkles className="w-3.5 h-3.5" />
          Next-Gen AI Natural Language to SQL
        </div>

        <h1 className="text-4xl sm:text-5xl font-extrabold tracking-tight text-white">
          Query Your Database with{' '}
          <span className="text-transparent bg-clip-text bg-gradient-to-r from-brand-400 to-indigo-400">
            Plain English
          </span>
        </h1>

        <p className="text-slate-400 text-sm sm:text-base leading-relaxed">
          Ask complex questions against PostgreSQL enterprise tables without
          writing a single line of SQL. Powered by Groq, FastAPI, and validated
          for strict read-only safety.
        </p>

      </section>

      {/* =====================================================
          QUERY INPUT
      ====================================================== */}

      <section className="max-w-4xl mx-auto">

        <form
          onSubmit={(e) => {
            e.preventDefault();
            handleGenerateSql();
          }}
          className="glass-panel p-4 sm:p-6 rounded-2xl shadow-glow relative border border-slate-700/60"
        >

          <div className="flex flex-col sm:flex-row gap-3">

            <div className="relative flex-1">

              <div className="absolute inset-y-0 left-0 pl-3.5 flex items-center pointer-events-none text-slate-500">
                <Search className="w-5 h-5" />
              </div>

              <input
                type="text"
                value={selectedPrompt}
                onChange={(e) =>
                  setSelectedPrompt(e.target.value)
                }
                placeholder="Ask any question, e.g., 'Who has salary above 25000?'"
                className="w-full pl-11 pr-4 py-3.5 rounded-xl bg-slate-900/90 border border-slate-700 text-white placeholder-slate-500 focus:outline-none focus:ring-2 focus:ring-brand-500 focus:border-transparent text-sm transition-all"
              />

            </div>

            <button
              type="submit"
              disabled={
                !selectedPrompt.trim() ||
                loading
              }
              className="px-6 py-3.5 rounded-xl bg-gradient-to-r from-brand-600 to-indigo-600 hover:from-brand-500 hover:to-indigo-500 disabled:opacity-50 disabled:cursor-not-allowed text-white font-medium text-sm flex items-center justify-center gap-2 transition-all shadow-lg hover:shadow-brand-500/25 cursor-pointer min-w-[150px]"
            >

              {loading ? (
                <>
                  <Loader2 className="w-4 h-4 animate-spin" />
                  <span>Executing...</span>
                </>
              ) : (
                <>
                  <Send className="w-4 h-4" />
                  <span>Generate SQL</span>
                </>
              )}

            </button>

          </div>

          <div className="mt-3 flex items-center justify-between text-xs text-slate-400">

            <span className="flex items-center gap-1.5">
              <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" />
              Safety Guardrails: Only SELECT queries permitted
            </span>

            <span className="hidden sm:inline text-slate-500">
              PostgreSQL 16 • 100 Employees
            </span>

          </div>

        </form>

      </section>

      {/* =====================================================
          ERROR MESSAGE
      ====================================================== */}

      {error && (
        <section className="max-w-4xl mx-auto animate-in fade-in slide-in-from-top-2 duration-300">

          <div className="p-4 rounded-xl bg-red-950/40 border border-red-800/60 flex items-start gap-3 text-red-200">

            <AlertCircle className="w-5 h-5 text-red-400 shrink-0 mt-0.5" />

            <div className="flex-1 space-y-1">

              <p className="font-semibold text-sm text-red-300">
                Query Failed
              </p>

              <p className="text-xs text-red-300/80 leading-relaxed">
                {error}
              </p>

            </div>

            <button
              type="button"
              onClick={() => handleGenerateSql()}
              className="px-3 py-1 bg-red-900/60 hover:bg-red-800/80 rounded-lg text-xs font-medium text-white transition-colors flex items-center gap-1.5 cursor-pointer"
            >
              <RefreshCw className="w-3 h-3" />
              Retry
            </button>

          </div>

        </section>
      )}

      {/* =====================================================
          LOADING
      ====================================================== */}

      {loading && (
        <section className="max-w-4xl mx-auto space-y-4 animate-pulse">

          <div className="p-5 rounded-2xl glass-panel border border-slate-800 space-y-3">

            <div className="h-5 bg-slate-800/80 rounded w-1/3" />

            <div className="h-20 bg-slate-900/90 rounded-xl border border-slate-800" />

          </div>

          <div className="p-5 rounded-2xl glass-panel border border-slate-800 space-y-3">

            <div className="h-5 bg-slate-800/80 rounded w-1/4" />

            <div className="h-40 bg-slate-900/90 rounded-xl border border-slate-800" />

          </div>

        </section>
      )}

      {/* =====================================================
          QUERY RESULT
      ====================================================== */}

      {!loading && queryResult && (

        <section className="max-w-4xl mx-auto space-y-6 animate-in fade-in slide-in-from-top-3 duration-300">

          {/* =================================================
              GENERATED SQL
          ================================================== */}

          {sqlToDisplay && (

            <div className="p-5 sm:p-6 rounded-2xl glass-panel border border-slate-800/90 shadow-xl space-y-3">

              <div className="flex items-center justify-between">

                <div className="flex items-center gap-2 text-sm font-semibold text-slate-200">

                  <Code2 className="w-4 h-4 text-brand-400" />

                  <span>
                    Generated PostgreSQL Query
                  </span>

                </div>

                <button
                  type="button"
                  onClick={handleCopySql}
                  className="inline-flex items-center gap-1.5 px-3 py-1 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-xs font-medium text-slate-300 transition-colors cursor-pointer border border-slate-700/50"
                >

                  {copied ? (
                    <>
                      <Check className="w-3.5 h-3.5 text-emerald-400" />
                      <span className="text-emerald-400">
                        Copied!
                      </span>
                    </>
                  ) : (
                    <>
                      <Copy className="w-3.5 h-3.5" />
                      <span>
                        Copy SQL
                      </span>
                    </>
                  )}

                </button>

              </div>

              <div className="relative">

                <pre className="p-4 rounded-xl bg-slate-950 border border-slate-800 text-emerald-400 font-mono text-xs sm:text-sm overflow-x-auto leading-relaxed shadow-inner">
                  <code>
                    {sqlToDisplay}
                  </code>
                </pre>

              </div>

            </div>

          )}

          {/* =================================================
              EXPLANATION
          ================================================== */}

          <div className="p-5 sm:p-6 rounded-2xl glass-panel border border-emerald-900/40 shadow-xl space-y-3">

            <div className="flex items-center gap-2 text-sm font-semibold text-slate-200">

              <HelpCircle className="w-4 h-4 text-emerald-400" />

              <span>
                Explanation
              </span>

            </div>

            <div className="p-4 rounded-xl bg-emerald-950/20 border border-emerald-900/40">

              <p className="text-sm text-slate-300 leading-relaxed">
                {queryResult.explanation || generateExplanation()}
              </p>

            </div>

          </div>

          {/* =================================================
              RESULTS TABLE
          ================================================== */}

          <div className="p-5 sm:p-6 rounded-2xl glass-panel border border-slate-800/90 shadow-xl space-y-4">

            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 pb-2 border-b border-slate-800/80">

              <div className="flex items-center gap-2">

                <Database className="w-4 h-4 text-indigo-400" />

                <h3 className="font-semibold text-sm text-white">
                  Query Results
                </h3>

                <span className="bg-brand-500/10 text-brand-400 text-xs font-medium px-2.5 py-0.5 rounded-full border border-brand-500/20">

                  {rows.length}{' '}
                  {rows.length === 1
                    ? 'row'
                    : 'rows'}{' '}
                  returned

                </span>

              </div>

              <div className="text-xs text-slate-500 font-mono">

                Model:{' '}
                {queryResult.model ||
                  'Groq / gpt-oss-20b'}

              </div>

            </div>

            {rows.length === 0 ? (

              <div className="py-12 text-center text-slate-400 space-y-2">

                <TableIcon className="w-8 h-8 mx-auto text-slate-600" />

                <p className="text-sm font-medium">
                  No records match this query.
                </p>

                <p className="text-xs text-slate-500">
                  The query executed successfully but returned 0 rows.
                </p>

              </div>

            ) : (

              <div className="overflow-x-auto rounded-xl border border-slate-800">

                <table className="w-full text-left text-xs sm:text-sm">

                  <thead className="bg-slate-900/90 text-slate-300 uppercase tracking-wider text-[11px] font-semibold border-b border-slate-800">

                    <tr>

                      {columns.map((col) => (

                        <th
                          key={col}
                          className="px-4 py-3 font-semibold"
                        >
                          {col.replace(/_/g, ' ')}
                        </th>

                      ))}

                    </tr>

                  </thead>

                  <tbody className="divide-y divide-slate-800/60 bg-slate-950/40">

                    {rows.map((row, rIdx) => (

                      <tr
                        key={rIdx}
                        className="hover:bg-slate-800/40 transition-colors"
                      >

                        {columns.map((col) => (

                          <td
                            key={col}
                            className="px-4 py-3 text-slate-200 whitespace-nowrap"
                          >

                            {formatCellValue(
                              col,
                              row[col]
                            )}

                          </td>

                        ))}

                      </tr>

                    ))}

                  </tbody>

                </table>

              </div>

            )}

          </div>

        </section>

      )}

      {/* =====================================================
          SUGGESTED QUESTIONS
      ====================================================== */}

      <section className="max-w-4xl mx-auto space-y-3">

        <div className="flex items-center gap-2 text-sm font-semibold text-slate-300">

          <HelpCircle className="w-4 h-4 text-brand-400" />

          <span>
            Recommended Sample Queries
          </span>

        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">

          {SAMPLE_PROMPTS.map((item) => (

            <button
              key={item.id}
              type="button"
              onClick={() =>
                handleSelectSample(item.prompt)
              }
              className="text-left p-4 rounded-xl glass-panel glass-panel-hover border border-slate-800 transition-all group cursor-pointer"
            >

              <div className="flex items-center justify-between mb-1.5">

                <span className="text-xs font-semibold text-brand-400 bg-brand-500/10 px-2 py-0.5 rounded border border-brand-500/20">

                  {item.category}

                </span>

                <span className="text-xs text-slate-500 group-hover:text-slate-300 transition-colors">

                  Try prompt →

                </span>

              </div>

              <p className="text-sm font-medium text-slate-200 group-hover:text-white mb-1">

                "{item.prompt}"

              </p>

              <p className="text-xs text-slate-400 line-clamp-1">

                {item.description}

              </p>

            </button>

          ))}

        </div>

      </section>

      {/* =====================================================
          DATABASE SCHEMA
      ====================================================== */}

      <section className="max-w-4xl mx-auto space-y-4 pt-4">

        <div className="flex items-center gap-2 text-sm font-semibold text-slate-300">

          <Layers className="w-4 h-4 text-indigo-400" />

          <span>
            Connected PostgreSQL Schema (5 Tables, 100 Employees)
          </span>

        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">

          {TABLES_SCHEMA.map((table) => (

            <div
              key={table.name}
              className="p-4 rounded-xl glass-panel border border-slate-800/80 space-y-2"
            >

              <div className="flex items-center gap-2 text-slate-200 font-semibold text-sm">

                <TableIcon className="w-4 h-4 text-brand-400" />

                <span>
                  {table.name}
                </span>

              </div>

              <div className="font-mono text-[11px] text-slate-400 bg-slate-900/80 p-2.5 rounded-lg border border-slate-800 break-words leading-relaxed">

                {table.columns}

              </div>

            </div>

          ))}

        </div>

      </section>

    </div>
  );
};