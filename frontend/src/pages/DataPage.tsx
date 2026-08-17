import React, { useEffect, useState, useMemo } from 'react';
import {
  Search,
  Download,
  RefreshCw,
  ArrowUpDown,
  ArrowUp,
  ArrowDown,
  FileSpreadsheet,
  Users,
  MapPin,
  DollarSign,
  Briefcase,
  GitBranch,
} from 'lucide-react';
import { fetchMasterDataset, fetchTableData } from '../services/api';


type DataViewMode = 'master' | 'employees' | 'address' | 'salary' | 'projects' | 'project_employee';

export const DataPage: React.FC = () => {
  const [activeView, setActiveView] = useState<DataViewMode>('master');
  const [data, setData] = useState<Record<string, any>[]>([]);
  const [columns, setColumns] = useState<string[]>([]);
  const [totalRows, setTotalRows] = useState<number>(0);
  const [loading, setLoading] = useState<boolean>(true);
  const [search, setSearch] = useState<string>('');
  const [sortColumn, setSortColumn] = useState<string>('');
  const [sortDirection, setSortDirection] = useState<'asc' | 'desc'>('asc');
  const [currentPage, setCurrentPage] = useState<number>(1);
  const [pageSize, setPageSize] = useState<number>(20);

  const viewTabs: { id: DataViewMode; label: string; icon: React.ComponentType<{ className?: string }> }[] = [
    { id: 'master', label: 'Master View (All Relations)', icon: Users },
    { id: 'employees', label: 'Employees', icon: Users },
    { id: 'address', label: 'Address', icon: MapPin },
    { id: 'salary', label: 'Salary', icon: DollarSign },
    { id: 'projects', label: 'Projects', icon: Briefcase },
    { id: 'project_employee', label: 'Project Allocations', icon: GitBranch },
  ];

  const loadData = async (view: DataViewMode) => {
    setLoading(true);
    setSearch('');
    setSortColumn('');
    setCurrentPage(1);

    try {
      if (view === 'master') {
        const res = await fetchMasterDataset(undefined, undefined, 200);
        setData(res.data);
        setColumns(res.columns);
        setTotalRows(res.total_rows);
      } else {
        const res = await fetchTableData(view, 200);
        setData(res.data);
        setColumns(res.columns);
        setTotalRows(res.total_rows);
      }
    } catch (err) {
      console.error('Failed to fetch table data', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData(activeView);
  }, [activeView]);

  // Search and Sort filtering
  const processedData = useMemo(() => {
    let result = [...data];

    if (search.trim()) {
      const term = search.toLowerCase();
      result = result.filter((row) =>
        Object.values(row).some((val) =>
          val !== null && val !== undefined && String(val).toLowerCase().includes(term)
        )
      );
    }

    if (sortColumn) {
      result.sort((a, b) => {
        const aVal = a[sortColumn];
        const bVal = b[sortColumn];

        if (aVal === bVal) return 0;
        if (aVal === null || aVal === undefined) return 1;
        if (bVal === null || bVal === undefined) return -1;

        const numA = Number(aVal);
        const numB = Number(bVal);

        if (!isNaN(numA) && !isNaN(numB)) {
          return sortDirection === 'asc' ? numA - numB : numB - numA;
        }

        const strA = String(aVal).toLowerCase();
        const strB = String(bVal).toLowerCase();
        return sortDirection === 'asc' ? strA.localeCompare(strB) : strB.localeCompare(strA);
      });
    }

    return result;
  }, [data, search, sortColumn, sortDirection]);

  // Pagination calculations
  const totalPages = Math.ceil(processedData.length / pageSize) || 1;

  // Auto-clamp current page if out of bounds
  useEffect(() => {
    if (currentPage > totalPages) {
      setCurrentPage(Math.max(1, totalPages));
    }
  }, [totalPages, currentPage]);

  const paginatedData = useMemo(() => {
    const start = (currentPage - 1) * pageSize;
    return processedData.slice(start, start + pageSize);
  }, [processedData, currentPage, pageSize]);

  // Calculate dynamic page numbers window
  const pageNumbers = useMemo(() => {
    if (totalPages <= 7) {
      return Array.from({ length: totalPages }, (_, i) => i + 1);
    }
    if (currentPage <= 4) {
      return [1, 2, 3, 4, 5, '...', totalPages];
    }
    if (currentPage >= totalPages - 3) {
      return [1, '...', totalPages - 4, totalPages - 3, totalPages - 2, totalPages - 1, totalPages];
    }
    return [1, '...', currentPage - 1, currentPage, currentPage + 1, '...', totalPages];
  }, [currentPage, totalPages]);

  const startIndex = processedData.length === 0 ? 0 : (currentPage - 1) * pageSize + 1;
  const endIndex = Math.min(currentPage * pageSize, processedData.length);

  const handleSort = (col: string) => {
    if (sortColumn === col) {
      setSortDirection(sortDirection === 'asc' ? 'desc' : 'asc');
    } else {
      setSortColumn(col);
      setSortDirection('asc');
    }
  };

  const handleExportCSV = () => {
    if (processedData.length === 0) return;
    const header = columns.join(',');
    const rows = processedData.map((r) =>
      columns.map((c) => `"${String(r[c] ?? '').replace(/"/g, '""')}"`).join(',')
    );
    const csvContent = 'data:text/csv;charset=utf-8,' + [header, ...rows].join('\n');
    const encodedUri = encodeURI(csvContent);
    const link = document.createElement('a');
    link.setAttribute('href', encodedUri);
    link.setAttribute('download', `${activeView}_dataset_${new Date().toISOString().slice(0, 10)}.csv`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };


  return (
    <div className="space-y-6">

      {/* Header Banner */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 p-6 rounded-2xl bg-gradient-to-r from-slate-900 via-indigo-950/40 to-slate-900 border border-slate-800 shadow-xl">
        <div className="flex items-center gap-4">
          <div className="w-12 h-12 rounded-xl bg-indigo-600/20 border border-indigo-500/30 flex items-center justify-center text-indigo-400">
            <FileSpreadsheet className="w-6 h-6" />
          </div>
          <div>
            <h1 className="text-xl font-bold text-white flex items-center gap-2">
              Database Explorer
              <span className="text-xs font-semibold px-2 py-0.5 rounded-full bg-emerald-500/20 text-emerald-300 border border-emerald-500/30">
                140 Records Online
              </span>
            </h1>
            <p className="text-xs text-slate-400 mt-1">
              Browse, search, sort, and export all live database records across all tables and unified master relations.
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2 self-start md:self-auto">
          <button
            onClick={() => loadData(activeView)}
            disabled={loading}
            className="flex items-center gap-1.5 px-3.5 py-2 bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 rounded-xl text-xs font-semibold transition shadow-md"
          >
            <RefreshCw className={`w-3.5 h-3.5 text-indigo-400 ${loading ? 'animate-spin' : ''}`} />
            <span>Refresh</span>
          </button>
          <button
            onClick={handleExportCSV}
            disabled={processedData.length === 0}
            className="flex items-center gap-1.5 px-3.5 py-2 bg-indigo-600 hover:bg-indigo-500 text-white font-semibold rounded-xl text-xs transition shadow-lg shadow-indigo-600/20"
          >
            <Download className="w-3.5 h-3.5" />
            <span>Export CSV</span>
          </button>
        </div>
      </div>

      {/* Table Selector Tabs */}
      <div className="flex items-center gap-2 overflow-x-auto no-scrollbar pb-1">
        {viewTabs.map((tab) => {
          const Icon = tab.icon;
          const isActive = activeView === tab.id;
          return (
            <button
              key={tab.id}
              onClick={() => setActiveView(tab.id)}
              className={`flex items-center gap-2 px-4 py-2 rounded-xl text-xs font-semibold whitespace-nowrap transition border ${
                isActive
                  ? 'bg-indigo-600/30 border-indigo-500 text-indigo-200 shadow-md'
                  : 'bg-slate-900/80 border-slate-800 text-slate-400 hover:bg-slate-800 hover:text-slate-200'
              }`}
            >
              <Icon className={`w-3.5 h-3.5 ${isActive ? 'text-indigo-400' : 'text-slate-500'}`} />
              <span>{tab.label}</span>
            </button>
          );
        })}
      </div>

      {/* Search & Stats Bar */}
      <div className="p-4 rounded-2xl bg-slate-900/80 border border-slate-800 shadow-lg flex flex-col md:flex-row items-center justify-between gap-4">
        {/* Search */}
        <div className="relative w-full md:w-80">
          <Search className="w-3.5 h-3.5 absolute left-3 top-2.5 text-slate-500" />
          <input
            type="text"
            placeholder={`Search across ${activeView}...`}
            value={search}
            onChange={(e) => {
              setSearch(e.target.value);
              setCurrentPage(1);
            }}
            className="w-full pl-9 pr-3 py-1.5 bg-slate-800/80 border border-slate-700/60 rounded-lg text-xs text-slate-200 focus:outline-none focus:border-indigo-500 transition"
          />
        </div>

        {/* Total stats & Page Size */}
        <div className="flex items-center gap-4 text-xs text-slate-400">
          <span>
            Showing <strong className="text-white">{processedData.length}</strong> of{' '}
            <strong className="text-white">{totalRows}</strong> records
          </span>

          <div className="flex items-center gap-2">
            <span>Per page:</span>
            <select
              value={pageSize}
              onChange={(e) => {
                setPageSize(Number(e.target.value));
                setCurrentPage(1);
              }}
              className="bg-slate-800 border border-slate-700 rounded-lg px-2 py-1 text-slate-200 focus:outline-none focus:border-indigo-500 text-xs"
            >
              <option value={15}>15</option>
              <option value={25}>25</option>
              <option value={50}>50</option>
              <option value={150}>150</option>
            </select>
          </div>
        </div>
      </div>

      {/* Main Data Table */}
      <div className="p-6 rounded-2xl bg-slate-900/90 border border-slate-800 shadow-xl space-y-4">
        {loading ? (
          <div className="py-20 text-center text-slate-500 text-xs">
            <RefreshCw className="w-6 h-6 animate-spin mx-auto mb-2 text-indigo-400" />
            Loading database records...
          </div>
        ) : paginatedData.length === 0 ? (
          <div className="py-16 text-center text-slate-500 text-xs">
            No records found matching your search.
          </div>
        ) : (
          <div className="overflow-x-auto rounded-xl border border-slate-800">
            <table className="w-full text-left text-xs">
              <thead className="bg-slate-800/90 text-slate-300 font-semibold border-b border-slate-700">
                <tr>
                  {columns.map((col) => {
                    const isSorted = sortColumn === col;
                    return (
                      <th
                        key={col}
                        onClick={() => handleSort(col)}
                        className="p-3 cursor-pointer hover:bg-slate-700/60 transition whitespace-nowrap select-none"
                      >
                        <div className="flex items-center gap-1.5 font-mono">
                          <span>{col}</span>
                          {isSorted ? (
                            sortDirection === 'asc' ? (
                              <ArrowUp className="w-3 h-3 text-indigo-400" />
                            ) : (
                              <ArrowDown className="w-3 h-3 text-indigo-400" />
                            )
                          ) : (
                            <ArrowUpDown className="w-3 h-3 text-slate-600 opacity-40 hover:opacity-100" />
                          )}
                        </div>
                      </th>
                    );
                  })}
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/60 bg-slate-900/40 font-mono">
                {paginatedData.map((row, idx) => (
                  <tr key={idx} className="hover:bg-slate-800/40 transition">
                    {columns.map((col) => {
                      const val = row[col];
                      const isSalary = col.includes('salary');
                      const isAge = col === 'age';
                      const isId = col.includes('id');

                      return (
                        <td key={col} className="p-3 whitespace-nowrap text-slate-300">
                          {val === null || val === undefined ? (
                            <span className="text-slate-600 italic">NULL</span>
                          ) : isSalary ? (
                            <span className="text-emerald-400 font-semibold">
                              ₹{Number(val).toLocaleString()}
                            </span>
                          ) : isAge ? (
                            <span className="px-2 py-0.5 rounded bg-indigo-950/50 text-indigo-300 border border-indigo-500/20 font-bold">
                              {val} yrs
                            </span>
                          ) : isId ? (
                            <span className="text-slate-400 font-semibold">{val}</span>
                          ) : (
                            String(val)
                          )}
                        </td>
                      );
                    })}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}

        {/* Pagination Navigation */}
        {!loading && totalPages > 1 && (
          <div className="flex flex-col sm:flex-row items-center justify-between gap-3 pt-4 text-xs border-t border-slate-800">
            <span className="text-slate-400">
              Showing <strong className="text-white">{startIndex}</strong> to <strong className="text-white">{endIndex}</strong> of{' '}
              <strong className="text-white">{processedData.length}</strong> entries (Page{' '}
              <strong className="text-indigo-400">{currentPage}</strong> of{' '}
              <strong className="text-white">{totalPages}</strong>)
            </span>

            <div className="flex items-center gap-1.5 overflow-x-auto no-scrollbar">
              {/* First Page Jump */}
              <button
                onClick={() => setCurrentPage(1)}
                disabled={currentPage === 1}
                className="px-2.5 py-1.5 bg-slate-800 hover:bg-slate-700 disabled:opacity-30 disabled:cursor-not-allowed text-slate-300 rounded-lg font-medium transition"
                title="First Page"
              >
                « First
              </button>

              {/* Previous Page */}
              <button
                onClick={() => setCurrentPage((p) => Math.max(p - 1, 1))}
                disabled={currentPage === 1}
                className="px-3 py-1.5 bg-slate-800 hover:bg-slate-700 disabled:opacity-30 disabled:cursor-not-allowed text-slate-300 rounded-lg font-medium transition"
              >
                Previous
              </button>

              {/* Dynamic Numbered Buttons */}
              <div className="flex items-center gap-1">
                {pageNumbers.map((p, idx) =>
                  p === '...' ? (
                    <span key={`dots-${idx}`} className="px-2 text-slate-500 select-none">
                      ...
                    </span>
                  ) : (
                    <button
                      key={`page-${p}`}
                      onClick={() => setCurrentPage(Number(p))}
                      className={`min-w-[32px] h-8 px-2 rounded-lg text-xs font-semibold transition ${
                        currentPage === p
                          ? 'bg-indigo-600 text-white shadow-md shadow-indigo-600/30 font-bold'
                          : 'bg-slate-800 text-slate-400 hover:bg-slate-700 hover:text-slate-200'
                      }`}
                    >
                      {p}
                    </button>
                  )
                )}
              </div>

              {/* Next Page */}
              <button
                onClick={() => setCurrentPage((p) => Math.min(p + 1, totalPages))}
                disabled={currentPage === totalPages}
                className="px-3 py-1.5 bg-slate-800 hover:bg-slate-700 disabled:opacity-30 disabled:cursor-not-allowed text-slate-300 rounded-lg font-medium transition"
              >
                Next
              </button>

              {/* Last Page Jump */}
              <button
                onClick={() => setCurrentPage(totalPages)}
                disabled={currentPage === totalPages}
                className="px-2.5 py-1.5 bg-slate-800 hover:bg-slate-700 disabled:opacity-30 disabled:cursor-not-allowed text-slate-300 rounded-lg font-medium transition"
                title="Last Page"
              >
                Last »
              </button>
            </div>
          </div>
        )}

      </div>
    </div>
  );
};
