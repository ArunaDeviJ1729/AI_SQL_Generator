import React, { useState, useMemo } from 'react';
import {
  BarChart,
  Bar,
  AreaChart,
  Area,
  PieChart,
  Pie,
  Cell,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Legend,
} from 'recharts';
import {
  BarChart3,
  TrendingUp,
  PieChart as PieIcon,
  LayoutGrid,
} from 'lucide-react';

interface DataVisualizerChartProps {
  columns: string[];
  rows: Record<string, any>[];
  question?: string;
}

const PALETTE = [
  '#6366f1', // Indigo
  '#06b6d4', // Cyan
  '#10b981', // Emerald
  '#f59e0b', // Amber
  '#ec4899', // Pink
  '#8b5cf6', // Violet
  '#3b82f6', // Blue
  '#14b8a6', // Teal
  '#f43f5e', // Rose
  '#84cc16', // Lime
];

type ChartType = 'bar' | 'area' | 'pie' | 'metrics';

export const DataVisualizerChart: React.FC<DataVisualizerChartProps> = ({
  columns,
  rows,
}) => {

  const [chartType, setChartType] = useState<ChartType>('bar');
  const [selectedXCol, setSelectedXCol] = useState<string>('');
  const [selectedYCol, setSelectedYCol] = useState<string>('');

  // 1. Detect candidate columns for Categorical (X-axis) and Numerical (Y-axis)
  const { catCols, numCols } = useMemo(() => {
    const num: string[] = [];
    const cat: string[] = [];

    if (rows.length === 0) return { catCols: cat, numCols: num };

    columns.forEach((col) => {
      const nonNullRow = rows.find(
        (r) => r[col] !== null && r[col] !== undefined && r[col] !== ''
      );
      if (!nonNullRow) return;

      const val = nonNullRow[col];
      const isNumeric =
        typeof val === 'number' ||
        (!isNaN(Number(val)) && !isNaN(parseFloat(String(val))));

      if (isNumeric && !col.toLowerCase().endsWith('_id')) {
        num.push(col);
      } else {
        cat.push(col);
      }
    });

    return { catCols: cat, numCols: num };
  }, [columns, rows]);

  // Determine active X and Y columns
  const activeX =
    selectedXCol && columns.includes(selectedXCol)
      ? selectedXCol
      : catCols[0] || columns[0] || '';

  const activeY =
    selectedYCol && columns.includes(selectedYCol)
      ? selectedYCol
      : numCols[0] || (columns.find((c) => c !== activeX) ?? columns[0]) || '';

  // Format chart data (limit to 15 items for clean visuals)
  const chartData = useMemo(() => {
    if (!rows.length || !activeX || !activeY) return [];

    return rows.slice(0, 15).map((row, idx) => {
      const rawX = row[activeX];
      const rawY = row[activeY];

      let label = rawX !== null && rawX !== undefined ? String(rawX) : `Item #${idx + 1}`;
      if (label.length > 20) {
        label = label.substring(0, 18) + '…';
      }

      const numVal = Number(rawY);
      const value = !isNaN(numVal) ? numVal : 1;

      return {
        name: label,
        value: value,
        fullRow: row,
      };
    });
  }, [rows, activeX, activeY]);

  // Metrics summary
  const metrics = useMemo(() => {
    if (!chartData.length) return null;
    const values = chartData.map((d) => d.value);
    const sum = values.reduce((a, b) => a + b, 0);
    const avg = sum / values.length;
    const max = Math.max(...values);
    const min = Math.min(...values);

    const maxItem = chartData.find((d) => d.value === max);
    const minItem = chartData.find((d) => d.value === min);

    return {
      count: rows.length,
      sum,
      avg,
      max,
      min,
      maxLabel: maxItem?.name || '—',
      minLabel: minItem?.name || '—',
    };
  }, [chartData, rows.length]);

  const formatTooltipValue = (value: any) => {
    const num = Number(value);
    if (isNaN(num)) return value;

    if (
      activeY.toLowerCase().includes('salary') ||
      activeY.toLowerCase().includes('amount') ||
      activeY.toLowerCase().includes('pay')
    ) {
      return new Intl.NumberFormat('en-IN', {
        style: 'currency',
        currency: 'INR',
        maximumFractionDigits: 0,
      }).format(num);
    }

    if (
      activeY.toLowerCase().includes('experience') ||
      activeY.toLowerCase().includes('exp')
    ) {
      return `${num.toFixed(1)} yrs`;
    }

    return num.toLocaleString();
  };

  if (!rows.length || !numCols.length) {
    return null;
  }

  return (
    <div className="p-5 sm:p-6 rounded-2xl glass-panel border border-slate-800/90 shadow-xl space-y-4">
      {/* Header & Chart Controls */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-3 border-b border-slate-800/80">
        <div className="flex items-center gap-2">
          <div className="p-1.5 rounded-lg bg-brand-500/10 text-brand-400 border border-brand-500/20">
            <TrendingUp className="w-4 h-4" />
          </div>
          <div>
            <h3 className="font-semibold text-sm text-white flex items-center gap-2">
              Visual Analytics & Chart
              <span className="text-[10px] px-2 py-0.5 rounded-full bg-indigo-500/10 text-indigo-400 border border-indigo-500/20 font-medium">
                Auto-Detected
              </span>
            </h3>
            <p className="text-xs text-slate-400">
              Plotting{' '}
              <span className="text-brand-300 font-mono">
                {activeY.replace(/_/g, ' ')}
              </span>{' '}
              by{' '}
              <span className="text-slate-300 font-mono">
                {activeX.replace(/_/g, ' ')}
              </span>
            </p>
          </div>
        </div>

        {/* Chart View Mode Tabs */}
        <div className="flex items-center gap-1 bg-slate-900/90 p-1 rounded-xl border border-slate-800 self-start sm:self-auto">
          <button
            type="button"
            onClick={() => setChartType('bar')}
            className={`px-2.5 py-1.5 rounded-lg text-xs font-medium flex items-center gap-1.5 transition-all cursor-pointer ${
              chartType === 'bar'
                ? 'bg-brand-600 text-white shadow-sm'
                : 'text-slate-400 hover:text-slate-200'
            }`}
          >
            <BarChart3 className="w-3.5 h-3.5" />
            <span>Bar</span>
          </button>

          <button
            type="button"
            onClick={() => setChartType('area')}
            className={`px-2.5 py-1.5 rounded-lg text-xs font-medium flex items-center gap-1.5 transition-all cursor-pointer ${
              chartType === 'area'
                ? 'bg-brand-600 text-white shadow-sm'
                : 'text-slate-400 hover:text-slate-200'
            }`}
          >
            <TrendingUp className="w-3.5 h-3.5" />
            <span>Area</span>
          </button>

          <button
            type="button"
            onClick={() => setChartType('pie')}
            className={`px-2.5 py-1.5 rounded-lg text-xs font-medium flex items-center gap-1.5 transition-all cursor-pointer ${
              chartType === 'pie'
                ? 'bg-brand-600 text-white shadow-sm'
                : 'text-slate-400 hover:text-slate-200'
            }`}
          >
            <PieIcon className="w-3.5 h-3.5" />
            <span>Pie</span>
          </button>

          <button
            type="button"
            onClick={() => setChartType('metrics')}
            className={`px-2.5 py-1.5 rounded-lg text-xs font-medium flex items-center gap-1.5 transition-all cursor-pointer ${
              chartType === 'metrics'
                ? 'bg-brand-600 text-white shadow-sm'
                : 'text-slate-400 hover:text-slate-200'
            }`}
          >
            <LayoutGrid className="w-3.5 h-3.5" />
            <span>Metrics</span>
          </button>
        </div>
      </div>

      {/* Axis Selectors if multiple columns exist */}
      {(catCols.length > 1 || numCols.length > 1) && (
        <div className="flex flex-wrap items-center gap-3 text-xs bg-slate-900/50 p-2.5 rounded-xl border border-slate-800/60">
          {catCols.length > 1 && (
            <div className="flex items-center gap-1.5">
              <span className="text-slate-400 font-medium">Category (X):</span>
              <select
                value={activeX}
                onChange={(e) => setSelectedXCol(e.target.value)}
                className="bg-slate-950 border border-slate-700 text-slate-200 rounded-lg px-2 py-1 text-xs focus:outline-none focus:ring-1 focus:ring-brand-500 cursor-pointer"
              >
                {catCols.map((c) => (
                  <option key={c} value={c}>
                    {c.replace(/_/g, ' ')}
                  </option>
                ))}
              </select>
            </div>
          )}

          {numCols.length > 1 && (
            <div className="flex items-center gap-1.5">
              <span className="text-slate-400 font-medium">Metric (Y):</span>
              <select
                value={activeY}
                onChange={(e) => setSelectedYCol(e.target.value)}
                className="bg-slate-950 border border-slate-700 text-slate-200 rounded-lg px-2 py-1 text-xs focus:outline-none focus:ring-1 focus:ring-brand-500 cursor-pointer"
              >
                {numCols.map((c) => (
                  <option key={c} value={c}>
                    {c.replace(/_/g, ' ')}
                  </option>
                ))}
              </select>
            </div>
          )}
        </div>
      )}

      {/* Chart Canvas / Render */}
      <div className="pt-2">
        {chartType === 'bar' && (
          <div className="h-64 sm:h-72 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart
                data={chartData}
                margin={{ top: 10, right: 10, left: 0, bottom: 25 }}
              >
                <defs>
                  <linearGradient id="barGradient" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="0%" stopColor="#6366f1" stopOpacity={0.9} />
                    <stop offset="100%" stopColor="#3b82f6" stopOpacity={0.6} />
                  </linearGradient>
                </defs>
                <CartesianGrid
                  strokeDasharray="3 3"
                  stroke="#334155"
                  opacity={0.4}
                  vertical={false}
                />
                <XAxis
                  dataKey="name"
                  stroke="#94a3b8"
                  fontSize={11}
                  tickLine={false}
                  interval={0}
                  angle={-25}
                  textAnchor="end"
                />
                <YAxis
                  stroke="#94a3b8"
                  fontSize={11}
                  tickLine={false}
                  axisLine={false}
                  tickFormatter={(v) =>
                    v >= 1000 ? `${(v / 1000).toFixed(0)}k` : String(v)
                  }
                />
                <Tooltip
                  content={({ active, payload }) => {
                    if (active && payload && payload.length) {
                      const item = payload[0];
                      return (
                        <div className="bg-slate-900 border border-slate-700 p-3 rounded-xl shadow-2xl text-xs space-y-1">
                          <p className="font-semibold text-white">
                            {item.payload.name}
                          </p>
                          <p className="text-indigo-400 font-mono">
                            {activeY.replace(/_/g, ' ')}:{' '}
                            <span className="font-bold text-white">
                              {formatTooltipValue(item.value)}
                            </span>
                          </p>
                        </div>
                      );
                    }
                    return null;
                  }}
                />
                <Bar
                  dataKey="value"
                  fill="url(#barGradient)"
                  radius={[6, 6, 0, 0]}
                  animationDuration={700}
                >
                  {chartData.map((_, index) => (
                    <Cell
                      key={`cell-${index}`}
                      fill={PALETTE[index % PALETTE.length]}
                      opacity={0.85}
                    />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        )}

        {chartType === 'area' && (
          <div className="h-64 sm:h-72 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart
                data={chartData}
                margin={{ top: 10, right: 10, left: 0, bottom: 25 }}
              >
                <defs>
                  <linearGradient id="areaGradient" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#06b6d4" stopOpacity={0.8} />
                    <stop offset="95%" stopColor="#06b6d4" stopOpacity={0.05} />
                  </linearGradient>
                </defs>
                <CartesianGrid
                  strokeDasharray="3 3"
                  stroke="#334155"
                  opacity={0.4}
                  vertical={false}
                />
                <XAxis
                  dataKey="name"
                  stroke="#94a3b8"
                  fontSize={11}
                  tickLine={false}
                  interval={0}
                  angle={-25}
                  textAnchor="end"
                />
                <YAxis
                  stroke="#94a3b8"
                  fontSize={11}
                  tickLine={false}
                  axisLine={false}
                  tickFormatter={(v) =>
                    v >= 1000 ? `${(v / 1000).toFixed(0)}k` : String(v)
                  }
                />
                <Tooltip
                  content={({ active, payload }) => {
                    if (active && payload && payload.length) {
                      const item = payload[0];
                      return (
                        <div className="bg-slate-900 border border-slate-700 p-3 rounded-xl shadow-2xl text-xs space-y-1">
                          <p className="font-semibold text-white">
                            {item.payload.name}
                          </p>
                          <p className="text-cyan-400 font-mono">
                            {activeY.replace(/_/g, ' ')}:{' '}
                            <span className="font-bold text-white">
                              {formatTooltipValue(item.value)}
                            </span>
                          </p>
                        </div>
                      );
                    }
                    return null;
                  }}
                />
                <Area
                  type="monotone"
                  dataKey="value"
                  stroke="#06b6d4"
                  strokeWidth={2.5}
                  fillOpacity={1}
                  fill="url(#areaGradient)"
                  animationDuration={800}
                />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        )}

        {chartType === 'pie' && (
          <div className="h-64 sm:h-72 w-full flex items-center justify-center">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Tooltip
                  content={({ active, payload }) => {
                    if (active && payload && payload.length) {
                      const item = payload[0];
                      return (
                        <div className="bg-slate-900 border border-slate-700 p-3 rounded-xl shadow-2xl text-xs space-y-1">
                          <p className="font-semibold text-white">
                            {item.name}
                          </p>
                          <p className="text-emerald-400 font-mono">
                            {activeY.replace(/_/g, ' ')}:{' '}
                            <span className="font-bold text-white">
                              {formatTooltipValue(item.value)}
                            </span>
                          </p>
                        </div>
                      );
                    }
                    return null;
                  }}
                />
                <Legend
                  wrapperStyle={{ fontSize: '11px', color: '#94a3b8' }}
                  layout="horizontal"
                  verticalAlign="bottom"
                  align="center"
                />
                <Pie
                  data={chartData}
                  dataKey="value"
                  nameKey="name"
                  cx="50%"
                  cy="45%"
                  innerRadius={45}
                  outerRadius={80}
                  paddingAngle={3}
                  animationDuration={800}
                >
                  {chartData.map((_, index) => (
                    <Cell
                      key={`pie-cell-${index}`}
                      fill={PALETTE[index % PALETTE.length]}
                    />
                  ))}
                </Pie>
              </PieChart>
            </ResponsiveContainer>
          </div>
        )}

        {chartType === 'metrics' && metrics && (
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 py-2">
            <div className="p-3.5 rounded-xl bg-slate-900/90 border border-slate-800 space-y-1">
              <span className="text-[11px] text-slate-400 font-medium uppercase tracking-wider">
                Total Records
              </span>
              <p className="text-xl font-bold text-white font-mono">
                {metrics.count}
              </p>
              <span className="text-[10px] text-slate-500">
                Returned from query
              </span>
            </div>

            <div className="p-3.5 rounded-xl bg-slate-900/90 border border-slate-800 space-y-1">
              <span className="text-[11px] text-slate-400 font-medium uppercase tracking-wider">
                Highest ({metrics.maxLabel})
              </span>
              <p className="text-xl font-bold text-emerald-400 font-mono">
                {formatTooltipValue(metrics.max)}
              </p>
              <span className="text-[10px] text-slate-500">Maximum value</span>
            </div>

            <div className="p-3.5 rounded-xl bg-slate-900/90 border border-slate-800 space-y-1">
              <span className="text-[11px] text-slate-400 font-medium uppercase tracking-wider">
                Average Value
              </span>
              <p className="text-xl font-bold text-indigo-400 font-mono">
                {formatTooltipValue(metrics.avg)}
              </p>
              <span className="text-[10px] text-slate-500">Mean of dataset</span>
            </div>

            <div className="p-3.5 rounded-xl bg-slate-900/90 border border-slate-800 space-y-1">
              <span className="text-[11px] text-slate-400 font-medium uppercase tracking-wider">
                Lowest ({metrics.minLabel})
              </span>
              <p className="text-xl font-bold text-cyan-400 font-mono">
                {formatTooltipValue(metrics.min)}
              </p>
              <span className="text-[10px] text-slate-500">Minimum value</span>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};
