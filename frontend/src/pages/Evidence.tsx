import { useState, useEffect } from 'react';
import { Plus, Search, Filter, Download, Barcode, ChevronLeft, ChevronRight } from 'lucide-react';
import { evidenceApi } from '@/api';
import { Evidence } from '@/types';
import { formatDate, getEvidenceStatusColor, formatStatus } from '@/utils/helpers';

export function EvidencePage() {
  const [evidence, setEvidence] = useState<Evidence[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');
  const [statusFilter, setStatusFilter] = useState('');
  const [page, setPage] = useState(1);
  const [showScanner, setShowScanner] = useState(false);

  useEffect(() => {
    fetchEvidence();
  }, [page, statusFilter]);

  const fetchEvidence = async () => {
    setIsLoading(true);
    try {
      const response = await evidenceApi.list({
        page,
        per_page: 20,
        status: statusFilter || undefined,
      });
      setEvidence(response.data);
    } catch (error) {
      console.error('Failed to fetch evidence:', error);
    } finally {
      setIsLoading(false);
    }
  };

  const handleBarcodeSearch = async (barcode: string) => {
    try {
      const response = await evidenceApi.getByBarcode(barcode);
      setEvidence([response.data]);
      setShowScanner(false);
    } catch {
      alert('Evidence not found');
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">Evidence Management</h1>
        <div className="flex gap-2">
          <button
            onClick={() => setShowScanner(true)}
            className="btn-secondary flex items-center gap-2"
          >
            <Barcode className="w-5 h-5" />
            Scan Barcode
          </button>
          <button className="btn-primary flex items-center gap-2">
            <Plus className="w-5 h-5" />
            Register Evidence
          </button>
        </div>
      </div>

      <div className="card">
        <div className="flex flex-col md:flex-row gap-4 mb-6">
          <div className="flex-1 relative">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
            <input
              type="text"
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              placeholder="Search by barcode, description..."
              className="input-field pl-10"
            />
          </div>
          <select
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
            className="select-field"
          >
            <option value="">All Status</option>
            <option value="collected">Collected</option>
            <option value="in_storage">In Storage</option>
            <option value="sent_for_analysis">Sent for Analysis</option>
            <option value="analyzed">Analyzed</option>
            <option value="returned">Returned</option>
            <option value="disposed">Disposed</option>
          </select>
          <button className="btn-secondary flex items-center gap-2">
            <Download className="w-4 h-4" />
            Export
          </button>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="border-b border-gray-200">
                <th className="table-header">Barcode</th>
                <th className="table-header">Case</th>
                <th className="table-header">Description</th>
                <th className="table-header">Type</th>
                <th className="table-header">Status</th>
                <th className="table-header">Collected</th>
                <th className="table-header">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {evidence.map((item) => (
                <tr key={item.evidence_id} className="hover:bg-gray-50">
                  <td className="table-cell font-mono font-medium">{item.barcode}</td>
                  <td className="table-cell">
                    <span className="text-primary-600">CASE-{item.case_id}</span>
                  </td>
                  <td className="table-cell max-w-xs truncate">
                    {item.description || 'N/A'}
                  </td>
                  <td className="table-cell capitalize">{item.evidence_type}</td>
                  <td className="table-cell">
                    <span
                      className={`badge ${getEvidenceStatusColor(item.status)}`}
                    >
                      {formatStatus(item.status)}
                    </span>
                  </td>
                  <td className="table-cell text-gray-500">
                    {formatDate(item.collected_date || item.created_at)}
                  </td>
                  <td className="table-cell">
                    <button className="text-primary-600 hover:text-primary-700 text-sm">
                      View
                    </button>
                  </td>
                </tr>
              ))}
              {evidence.length === 0 && !isLoading && (
                <tr>
                  <td colSpan={7} className="table-cell text-center py-12 text-gray-500">
                    No evidence items found
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>

        {evidence.length > 0 && (
          <div className="flex items-center justify-between mt-4 pt-4 border-t border-gray-200">
            <p className="text-sm text-gray-500">Showing 1-{evidence.length} items</p>
            <div className="flex items-center gap-2">
              <button
                onClick={() => setPage(page - 1)}
                disabled={page === 1}
                className="p-2 rounded-lg border border-gray-300 hover:bg-gray-50 disabled:opacity-50"
              >
                <ChevronLeft className="w-4 h-4" />
              </button>
              <span className="text-sm">Page {page}</span>
              <button
                onClick={() => setPage(page + 1)}
                disabled={evidence.length < 20}
                className="p-2 rounded-lg border border-gray-300 hover:bg-gray-50 disabled:opacity-50"
              >
                <ChevronRight className="w-4 h-4" />
              </button>
            </div>
          </div>
        )}
      </div>

      {showScanner && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
          <div className="bg-white rounded-xl p-6 w-full max-w-md">
            <h3 className="text-lg font-semibold mb-4">Scan Barcode</h3>
            <input
              type="text"
              placeholder="Enter barcode manually"
              className="input-field mb-4"
              onKeyDown={(e) => {
                if (e.key === 'Enter') {
                  handleBarcodeSearch((e.target as HTMLInputElement).value);
                }
              }}
            />
            <div className="flex gap-2 justify-end">
              <button
                onClick={() => setShowScanner(false)}
                className="btn-secondary"
              >
                Cancel
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
