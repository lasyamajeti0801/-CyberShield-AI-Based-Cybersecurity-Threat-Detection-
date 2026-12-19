import React, { useMemo, useState } from 'react';
import { Search } from 'lucide-react';

export interface ColumnDef<T> {
  key: string;
  header: string;
  render: (row: T) => React.ReactNode;
}

interface DataTableProps<T> {
  data: T[];
  columns: ColumnDef<T>[];
  searchPlaceholder?: string;
  filterKey?: keyof T;
  filterOptions?: string[];
  emptyMessage?: string;
}

export function DataTable<T extends object>({
  data,
  columns,
  searchPlaceholder = 'Search records...',
  filterKey,
  filterOptions,
  emptyMessage = 'No matching records found.',
}: DataTableProps<T>) {
  const [query, setQuery] = useState('');
  const [selectedFilter, setSelectedFilter] = useState('ALL');

  const filtered = useMemo(() => {
    return data.filter((item) => {
      if (filterKey && selectedFilter !== 'ALL') {
        const val = String(item[filterKey] ?? '').toUpperCase();
        if (val !== selectedFilter.toUpperCase()) return false;
      }
      if (!query.trim()) return true;
      const q = query.toLowerCase();
      return JSON.stringify(item).toLowerCase().includes(q);
    });
  }, [data, query, filterKey, selectedFilter]);

  return (
    <div className="rounded-2xl border border-slate-200 dark:border-cyber-border bg-white dark:bg-cyber-navy/85 overflow-hidden">
      <div className="flex flex-col sm:flex-row gap-3 p-4 border-b border-slate-200 dark:border-cyber-border">
        <div className="relative flex-1">
          <Search className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder={searchPlaceholder}
            className="w-full pl-9 pr-3 py-2 text-sm rounded-xl border border-slate-200 dark:border-cyber-border bg-slate-50 dark:bg-cyber-black/60 focus:outline-none focus:border-cyan-500"
          />
        </div>
        {filterKey && filterOptions && (
          <select
            value={selectedFilter}
            onChange={(e) => setSelectedFilter(e.target.value)}
            aria-label="Filter table records"
            className="px-3 py-2 text-sm rounded-xl border border-slate-200 dark:border-cyber-border bg-slate-50 dark:bg-cyber-black/60 focus:outline-none focus:border-cyan-500"
          >
            <option value="ALL">All</option>
            {filterOptions.map((opt) => (
              <option key={opt} value={opt}>
                {opt}
              </option>
            ))}
          </select>
        )}
      </div>

      <div className="overflow-x-auto">
        <table className="w-full text-left text-sm">
          <thead className="bg-slate-50 dark:bg-cyber-black/50 text-xs uppercase text-slate-500 dark:text-slate-400">
            <tr>
              {columns.map((col) => (
                <th key={col.key} className="px-4 py-3 font-semibold whitespace-nowrap">
                  {col.header}
                </th>
              ))}
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-200 dark:divide-cyber-border/70">
            {filtered.length === 0 ? (
              <tr>
                <td colSpan={columns.length} className="px-4 py-8 text-center text-slate-500">
                  {emptyMessage}
                </td>
              </tr>
            ) : (
              filtered.map((row, idx) => (
                <tr
                  key={idx}
                  className="hover:bg-slate-50/70 dark:hover:bg-slate-800/30 transition-colors"
                >
                  {columns.map((col) => (
                    <td key={col.key} className="px-4 py-3 align-middle">
                      {col.render(row)}
                    </td>
                  ))}
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
