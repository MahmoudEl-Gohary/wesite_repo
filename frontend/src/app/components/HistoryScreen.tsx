import { useState, useEffect, useCallback } from 'react';
import { Search, Filter, Eye, FileText, MessageCircle, Calendar, ChevronDown, Download, TrendingUp, Clock, Loader2 } from 'lucide-react';
import { Button } from './ui/button';
import { Input } from './ui/input';
import { Badge } from './ui/badge';
import { Table, TableHeader, TableBody, TableRow, TableHead, TableCell } from './ui/table';
import { getHistory, type AnalysisResponse, type AnalysisListResponse } from '../../api/client';

interface HistoryItem {
  id: string;
  date: string;
  type: 'report' | 'qa';
  patientId: string;
  bodyPart: string;
  findings: string;
  status: 'completed' | 'processing';
}

export function HistoryScreen() {
  const [searchQuery, setSearchQuery] = useState('');
  const [filterType, setFilterType] = useState<'all' | 'report' | 'qa'>('all');
  const [sortBy, setSortBy] = useState<'newest' | 'oldest'>('newest');
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(true);
  const [historyData, setHistoryData] = useState<AnalysisListResponse | null>(null);

  const fetchHistory = useCallback(async () => {
    setLoading(true);
    try {
      const data = await getHistory({
        search: searchQuery || undefined,
        type: filterType === 'all' ? undefined : filterType,
        sort: sortBy,
        page,
        per_page: 10,
      });
      setHistoryData(data);
    } catch (err) {
      console.error('Failed to fetch history:', err);
    } finally {
      setLoading(false);
    }
  }, [searchQuery, filterType, sortBy, page]);

  useEffect(() => {
    fetchHistory();
  }, [fetchHistory]);

  const items: HistoryItem[] = (historyData?.items || []).map((a: AnalysisResponse) => ({
    id: a.id,
    date: a.created_at,
    type: a.type as 'report' | 'qa',
    patientId: a.patient_id || '—',
    bodyPart: a.body_part || '—',
    findings: a.findings || (a.type === 'qa' ? `${a.qa_messages.length} Q&A messages` : '—'),
    status: a.status as 'completed' | 'processing',
  }));

  const total = historyData?.total || 0;
  const pages = historyData?.pages || 0;
  const reportCount = items.filter(h => h.type === 'report').length;
  const qaCount = items.filter(h => h.type === 'qa').length;

  const formatDate = (dateString: string) => {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', { 
      month: 'short', 
      day: 'numeric', 
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  return (
    <div className="flex-1 overflow-auto bg-slate-50">
      <div className="p-8 max-w-[1600px] mx-auto">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-2xl font-bold text-slate-900 mb-1">
            Analysis History
          </h1>
          <p className="text-sm text-slate-500">
            View and manage your previous diagnostic analyses
          </p>
        </div>

        {/* Stats Cards */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
          <div className="bg-white rounded-xl border border-slate-200 p-5">
            <div className="flex items-center gap-3">
              <div className="p-2 rounded-lg bg-blue-50">
                <TrendingUp size={18} className="text-blue-600" />
              </div>
              <div>
                <p className="text-2xl font-bold text-slate-900">{total}</p>
                <p className="text-xs text-slate-500">Total Analyses</p>
              </div>
            </div>
          </div>
          <div className="bg-white rounded-xl border border-slate-200 p-5">
            <div className="flex items-center gap-3">
              <div className="p-2 rounded-lg bg-blue-50">
                <FileText size={18} className="text-blue-600" />
              </div>
              <div>
                <p className="text-2xl font-bold text-slate-900">{reportCount}</p>
                <p className="text-xs text-slate-500">Reports</p>
              </div>
            </div>
          </div>
          <div className="bg-white rounded-xl border border-slate-200 p-5">
            <div className="flex items-center gap-3">
              <div className="p-2 rounded-lg bg-purple-50">
                <MessageCircle size={18} className="text-purple-600" />
              </div>
              <div>
                <p className="text-2xl font-bold text-slate-900">{qaCount}</p>
                <p className="text-xs text-slate-500">Q&A Sessions</p>
              </div>
            </div>
          </div>
          <div className="bg-white rounded-xl border border-slate-200 p-5">
            <div className="flex items-center gap-3">
              <div className="p-2 rounded-lg bg-emerald-50">
                <Clock size={18} className="text-emerald-600" />
              </div>
              <div>
                <p className="text-2xl font-bold text-slate-900">2.3s</p>
                <p className="text-xs text-slate-500">Avg. Analysis Time</p>
              </div>
            </div>
          </div>
        </div>

        {/* Filters */}
        <div className="bg-white rounded-xl border border-slate-200 mb-6 p-5">
          <div className="flex flex-wrap gap-3">
            {/* Search Bar */}
            <div className="flex-1 min-w-[280px] relative">
              <Search 
                size={18} 
                className="absolute left-3.5 top-1/2 -translate-y-1/2 text-slate-400 z-10"
              />
              <Input
                type="text"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                placeholder="Search by patient ID, body part, or findings..."
                className="pl-10 h-10 rounded-lg border-slate-200 bg-slate-50 focus-visible:ring-blue-500/20 focus-visible:border-blue-500 focus-visible:bg-white text-sm"
              />
            </div>

            {/* Type Filter */}
            <div className="relative">
              <Filter 
                size={16} 
                className="absolute left-3.5 top-1/2 -translate-y-1/2 text-slate-400 z-10"
              />
              <select
                value={filterType}
                onChange={(e) => setFilterType(e.target.value as 'all' | 'report' | 'qa')}
                className="pl-10 pr-9 h-10 rounded-lg border border-slate-200 focus:outline-none focus-visible:ring-[3px] focus-visible:ring-blue-500/20 focus-visible:border-blue-500 appearance-none cursor-pointer bg-slate-50 text-slate-700 text-sm transition-all"
              >
                <option value="all">All Types</option>
                <option value="report">Reports Only</option>
                <option value="qa">Q&A Only</option>
              </select>
              <ChevronDown 
                size={16} 
                className="absolute right-3 top-1/2 -translate-y-1/2 pointer-events-none text-slate-400"
              />
            </div>

            {/* Sort By */}
            <div className="relative">
              <Calendar 
                size={16} 
                className="absolute left-3.5 top-1/2 -translate-y-1/2 text-slate-400 z-10"
              />
              <select
                value={sortBy}
                onChange={(e) => setSortBy(e.target.value as 'newest' | 'oldest')}
                className="pl-10 pr-9 h-10 rounded-lg border border-slate-200 focus:outline-none focus-visible:ring-[3px] focus-visible:ring-blue-500/20 focus-visible:border-blue-500 appearance-none cursor-pointer bg-slate-50 text-slate-700 text-sm transition-all"
              >
                <option value="newest">Newest First</option>
                <option value="oldest">Oldest First</option>
              </select>
              <ChevronDown 
                size={16} 
                className="absolute right-3 top-1/2 -translate-y-1/2 pointer-events-none text-slate-400"
              />
            </div>
          </div>

          <div className="mt-3 pt-3 border-t border-slate-100">
            <p className="text-sm text-slate-500">
              Showing <span className="font-semibold text-slate-700">{items.length}</span> of <span className="font-semibold text-slate-700">{total}</span> result{total !== 1 ? 's' : ''}
            </p>
          </div>
        </div>

        {/* Table */}
        <div className="bg-white rounded-xl border border-slate-200 overflow-hidden">
          <Table>
            <TableHeader>
              <TableRow className="bg-slate-50 border-b border-slate-200 hover:bg-slate-50">
                <TableHead className="px-5 py-3.5 text-xs font-semibold text-slate-500 uppercase tracking-wider">Date & Time</TableHead>
                <TableHead className="px-5 py-3.5 text-xs font-semibold text-slate-500 uppercase tracking-wider">Patient ID</TableHead>
                <TableHead className="px-5 py-3.5 text-xs font-semibold text-slate-500 uppercase tracking-wider">Type</TableHead>
                <TableHead className="px-5 py-3.5 text-xs font-semibold text-slate-500 uppercase tracking-wider">Body Part</TableHead>
                <TableHead className="px-5 py-3.5 text-xs font-semibold text-slate-500 uppercase tracking-wider">Key Findings</TableHead>
                <TableHead className="px-5 py-3.5 text-xs font-semibold text-slate-500 uppercase tracking-wider">Status</TableHead>
                <TableHead className="px-5 py-3.5 text-xs font-semibold text-slate-500 uppercase tracking-wider text-right">Actions</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {loading ? (
                <TableRow>
                  <TableCell colSpan={7} className="text-center py-12">
                    <div className="flex items-center justify-center gap-2">
                      <Loader2 size={18} className="animate-spin text-blue-500" />
                      <span className="text-sm text-slate-500">Loading...</span>
                    </div>
                  </TableCell>
                </TableRow>
              ) : (
                items.map((item) => (
                <TableRow 
                  key={item.id}
                  className="border-b border-slate-100 hover:bg-blue-50/50 transition-colors"
                >
                  <TableCell className="px-5 py-3.5 text-sm text-slate-600">
                    {formatDate(item.date)}
                  </TableCell>
                  <TableCell className="px-5 py-3.5">
                    <span className="text-sm font-mono font-medium text-slate-900 bg-slate-100 px-2 py-0.5 rounded">{item.patientId}</span>
                  </TableCell>
                  <TableCell className="px-5 py-3.5">
                    <Badge variant={item.type === 'report' ? 'report' : 'qa'}>
                      {item.type === 'report' ? (
                        <>
                          <FileText size={12} />
                          Report
                        </>
                      ) : (
                        <>
                          <MessageCircle size={12} />
                          Q&A
                        </>
                      )}
                    </Badge>
                  </TableCell>
                  <TableCell className="px-5 py-3.5 text-sm text-slate-700 font-medium">
                    {item.bodyPart}
                  </TableCell>
                  <TableCell className="px-5 py-3.5 text-sm text-slate-500 max-w-md">
                    <p className="truncate">{item.findings}</p>
                  </TableCell>
                  <TableCell className="px-5 py-3.5">
                    <span className="inline-flex items-center gap-1.5 text-xs font-medium text-emerald-700 bg-emerald-50 px-2.5 py-1 rounded-full">
                      <span className="w-1.5 h-1.5 rounded-full bg-emerald-500" />
                      Completed
                    </span>
                  </TableCell>
                  <TableCell className="px-5 py-3.5 text-right">
                    <div className="flex items-center justify-end gap-1">
                      <button
                        className="p-2 rounded-lg text-slate-400 hover:text-blue-600 hover:bg-blue-50 transition-colors"
                        aria-label="View details"
                        title="View Details"
                      >
                        <Eye size={16} />
                      </button>
                      <button
                        className="p-2 rounded-lg text-slate-400 hover:text-blue-600 hover:bg-blue-50 transition-colors"
                        aria-label="Download"
                        title="Download"
                      >
                        <Download size={16} />
                      </button>
                    </div>
                  </TableCell>
                </TableRow>
                ))
              )}
            </TableBody>
          </Table>

          {/* Empty State */}
          {items.length === 0 && !loading && (
            <div className="p-12 text-center">
              <div className="w-14 h-14 rounded-xl mx-auto mb-3 flex items-center justify-center bg-slate-100">
                <Search size={24} className="text-slate-400" />
              </div>
              <h3 className="text-base font-semibold text-slate-700 mb-1">
                No results found
              </h3>
              <p className="text-sm text-slate-500">
                Try adjusting your search or filter criteria
              </p>
            </div>
          )}
        </div>

        {/* Pagination */}
        {pages > 0 && (
          <div className="mt-5 flex items-center justify-between">
            <p className="text-sm text-slate-500">
              Page {page} of {pages} ({total} total)
            </p>
            <div className="flex gap-1.5">
              <Button variant="outline" size="sm" className="rounded-lg border-slate-200 text-slate-500" disabled={page <= 1} onClick={() => setPage(p => p - 1)}>
                Previous
              </Button>
              <Button size="sm" className="rounded-lg bg-blue-600 hover:bg-blue-700 text-white min-w-[36px]">
                {page}
              </Button>
              <Button variant="outline" size="sm" className="rounded-lg border-slate-200 text-slate-500" disabled={page >= pages} onClick={() => setPage(p => p + 1)}>
                Next
              </Button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
