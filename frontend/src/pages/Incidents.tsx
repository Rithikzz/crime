import { useState, useEffect } from 'react';
import { incidentsApi } from '@/api';
import { Incident } from '@/types';
import { formatDateTime, formatStatus } from '@/utils/helpers';
import { Plus, Search, Filter } from 'lucide-react';

export function IncidentsPage() {
  const [incidents, setIncidents] = useState<Incident[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');

  useEffect(() => {
    fetchIncidents();
  }, []);

  const fetchIncidents = async () => {
    setIsLoading(true);
    try {
      const response = await incidentsApi.list({ search: searchTerm || undefined });
      setIncidents(response.data);
    } catch (error) {
      console.error('Failed to fetch incidents:', error);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">Incidents</h1>
        <button className="btn-primary flex items-center gap-2">
          <Plus className="w-5 h-5" />
          Log Incident
        </button>
      </div>

      <div className="card">
        <div className="flex flex-col md:flex-row gap-4 mb-6">
          <div className="flex-1 relative">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
            <input
              type="text"
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              placeholder="Search incidents..."
              className="input-field pl-10"
            />
          </div>
          <button className="btn-secondary flex items-center gap-2">
            <Filter className="w-4 h-4" />
            Filters
          </button>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="border-b border-gray-200">
                <th className="table-header">ID</th>
                <th className="table-header">Type</th>
                <th className="table-header">Location</th>
                <th className="table-header">Date/Time</th>
                <th className="table-header">Reported By</th>
                <th className="table-header">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {incidents.map((incident) => (
                <tr key={incident.incident_id} className="hover:bg-gray-50">
                  <td className="table-cell font-medium">INC-{incident.incident_id}</td>
                  <td className="table-cell capitalize">{incident.incident_type}</td>
                  <td className="table-cell max-w-xs truncate">
                    {incident.location_text || 'N/A'}
                  </td>
                  <td className="table-cell">
                    {formatDateTime(incident.incident_date)}
                  </td>
                  <td className="table-cell">{incident.reported_by || 'Anonymous'}</td>
                  <td className="table-cell">
                    <span
                      className={`badge ${incident.is_verified ? 'badge-success' : 'badge-warning'}`}
                    >
                      {incident.is_verified ? 'Verified' : 'Pending'}
                    </span>
                  </td>
                </tr>
              ))}
              {incidents.length === 0 && !isLoading && (
                <tr>
                  <td colSpan={6} className="table-cell text-center py-12 text-gray-500">
                    No incidents found
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
