import { useState, useEffect } from 'react';
import { Plus, Search, Filter } from 'lucide-react';
import { suspectsApi } from '@/api';
import { Suspect } from '@/types';
import { formatDate } from '@/utils/helpers';

export function SuspectsPage() {
  const [suspects, setSuspects] = useState<Suspect[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');

  useEffect(() => {
    fetchSuspects();
  }, []);

  const fetchSuspects = async () => {
    setIsLoading(true);
    try {
      const response = await suspectsApi.list({ search: searchTerm || undefined });
      setSuspects(response.data);
    } catch (error) {
      console.error('Failed to fetch suspects:', error);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">Suspects</h1>
        <button className="btn-primary flex items-center gap-2">
          <Plus className="w-5 h-5" />
          Add Suspect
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
              placeholder="Search by name, phone..."
              className="input-field pl-10"
            />
          </div>
          <button className="btn-secondary flex items-center gap-2">
            <Filter className="w-4 h-4" />
            Filters
          </button>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {suspects.map((suspect) => (
            <div
              key={suspect.suspect_id}
              className="border border-gray-200 rounded-lg p-4 hover:shadow-md transition-shadow cursor-pointer"
            >
              <div className="flex items-start gap-3">
                <div className="w-12 h-12 bg-gray-200 rounded-full flex items-center justify-center">
                  <span className="text-xl font-semibold text-gray-600">
                    {suspect.first_name[0]}
                    {suspect.last_name[0]}
                  </span>
                </div>
                <div className="flex-1">
                  <h3 className="font-semibold text-gray-900">
                    {suspect.first_name} {suspect.last_name}
                  </h3>
                  <p className="text-sm text-gray-500">
                    {suspect.date_of_birth
                      ? `DOB: ${formatDate(suspect.date_of_birth)}`
                      : 'DOB: Unknown'}
                  </p>
                  <p className="text-sm text-gray-500 capitalize">{suspect.gender || 'Unknown'}</p>
                </div>
              </div>
              <div className="mt-3 pt-3 border-t border-gray-100">
                <p className="text-sm text-gray-500">
                  {suspect.phone || 'No phone'}
                </p>
                <p className="text-sm text-gray-500 truncate">
                  {suspect.address || 'No address'}
                </p>
              </div>
            </div>
          ))}
          {suspects.length === 0 && !isLoading && (
            <div className="col-span-full text-center py-12 text-gray-500">
              No suspects found
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
