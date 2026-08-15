import React from 'react';

interface LoadingSkeletonProps {
  rows?: number;
  columns?: number;
}

export const LoadingSkeleton: React.FC<LoadingSkeletonProps> = ({
  rows = 5,
  columns = 6,
}) => {
  return (
    <div className="w-full space-y-3 animate-pulse">
      {/* Header skeleton */}
      <div className="h-10 bg-slate-800/60 rounded-xl w-full border border-slate-700/40" />

      {/* Row skeletons */}
      {Array.from({ length: rows }).map((_, rIdx) => (
        <div
          key={rIdx}
          className="h-14 bg-slate-900/60 rounded-xl w-full border border-slate-800/60 flex items-center px-4 gap-4"
        >
          {Array.from({ length: columns }).map((_, cIdx) => (
            <div
              key={cIdx}
              className="h-4 bg-slate-800/80 rounded-md"
              style={{
                width: cIdx === 0 ? '40px' : cIdx === 1 ? '160px' : '100px',
              }}
            />
          ))}
        </div>
      ))}
    </div>
  );
};
