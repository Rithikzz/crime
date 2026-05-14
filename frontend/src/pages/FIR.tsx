import React, { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import {
  Plus,
  Search,
  Filter,
  Download,
  ChevronLeft,
  ChevronRight,
  MoreVertical,
  Eye,
  CheckCircle,
  XCircle,
  FileText,
  MapPin,
  Calendar,
  Phone
} from 'lucide-react';
import { Layout } from '@/components/layout/Layout';
import { Button, Card, Badge, Input, Select, Modal, Textarea, PageLoader, EmptyState } from '@/components/ui';
import { useFIRStore } from '@/store/firStore';
import { formatDate, formatStatus, getStatusColor, formatIncidentType, getIncidentTypeColor } from '@/utils/helpers';
import type { FIRCreate } from '@/types';
import toast from 'react-hot-toast';

const incidentTypeOptions = [
  { value: 'theft', label: 'Theft' },
  { value: 'assault', label: 'Assault' },
  { value: 'robbery', label: 'Robbery' },
  { value: 'burglary', label: 'Burglary' },
  { value: 'fraud', label: 'Fraud' },
  { value: 'cybercrime', label: 'Cybercrime' },
  { value: 'homicide', label: 'Homicide' },
  { value: 'kidnapping', label: 'Kidnapping' },
  { value: 'vandalism', label: 'Vandalism' },
  { value: 'drug_offense', label: 'Drug Offense' },
  { value: 'other', label: 'Other' }
];

export default function FIRPage() {
  const navigate = useNavigate();
  const {
    firs,
    pagination,
    isLoading,
    filters,
    fetchFIRs,
    createFIR,
    verifyFIR,
    closeFIR,
    setFilters,
    setPage
  } = useFIRStore();

  const [showFilters, setShowFilters] = useState(false);
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [showDetailModal, setShowDetailModal] = useState(false);
  const [selectedFIR, setSelectedFIR] = useState<typeof firs[0] | null>(null);
  const [searchTerm, setSearchTerm] = useState('');

  const [newFIR, setNewFIR] = useState<FIRCreate>({
    incident_type: 'theft',
    incident_date: new Date().toISOString().split('T')[0],
    incident_description: '',
    incident_location: '',
    reporter_name: ''
  });

  useEffect(() => {
    fetchFIRs();
  }, [pagination.page, filters]);

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    setFilters({ ...filters, search: searchTerm });
  };

  const handleCreateFIR = async () => {
    const description = newFIR.incident_description?.trim() || '';
    const location = newFIR.incident_location?.trim() || '';
    const reporter = newFIR.reporter_name?.trim() || '';

    if (description.length < 10) {
      toast.error('Incident description must be at least 10 characters', { id: 'fir-create-error' });
      return;
    }

    if (location.length < 5) {
      toast.error('Incident location must be at least 5 characters', { id: 'fir-create-error' });
      return;
    }

    if (reporter.length < 2) {
      toast.error('Reporter name must be at least 2 characters', { id: 'fir-create-error' });
      return;
    }

    try {
      const fir = await createFIR({
        ...newFIR,
        incident_description: description,
        incident_location: location,
        reporter_name: reporter,
      });
      toast.success(`FIR ${fir.fir_number} created successfully`);
      setShowCreateModal(false);
      setNewFIR({
        incident_type: 'theft',
        incident_date: new Date().toISOString().split('T')[0],
        incident_description: '',
        incident_location: '',
        reporter_name: ''
      });
      fetchFIRs();
    } catch (error: any) {
      const detail = error?.response?.data?.detail;
      const message = Array.isArray(detail)
        ? detail.map((d: any) => d?.msg).filter(Boolean).join(', ')
        : detail || 'Failed to create FIR';
      toast.error(message, { id: 'fir-create-error' });
    }
  };

  const handleVerifyFIR = async (id: number, isVerified: boolean) => {
    try {
      await verifyFIR(id, isVerified);
      toast.success(`FIR ${isVerified ? 'verified' : 'unverified'} successfully`);
      fetchFIRs();
    } catch {
      toast.error('Failed to verify FIR');
    }
  };

  const handleCloseFIR = async (id: number) => {
    if (window.confirm('Are you sure you want to close this FIR?')) {
      try {
        await closeFIR(id);
        toast.success('FIR closed successfully');
      } catch {
        toast.error('Failed to close FIR');
      }
    }
  };

  const openDetailModal = (fir: typeof firs[0]) => {
    setSelectedFIR(fir);
    setShowDetailModal(true);
  };

  return (
    <Layout>
      <div className="space-y-6">
        {/* Header */}
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
          <div>
            <h1 className="text-2xl font-bold text-secondary-900">FIR Records</h1>
            <p className="text-secondary-500">Manage First Information Reports</p>
          </div>
          <Button onClick={() => setShowCreateModal(true)}>
            <Plus size={20} />
            <span className="ml-2">New FIR</span>
          </Button>
        </div>

        {/* Filters */}
        <Card>
          <div className="flex flex-col md:flex-row gap-4 mb-4">
            <form onSubmit={handleSearch} className="flex-1">
              <div className="relative">
                <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-secondary-400" />
                <input
                  type="text"
                  value={searchTerm}
                  onChange={(e) => setSearchTerm(e.target.value)}
                  placeholder="Search by FIR number, reporter name, location..."
                  className="input pl-10"
                />
              </div>
            </form>
            <div className="flex gap-2">
              <Button
                variant="secondary"
                onClick={() => setShowFilters(!showFilters)}
              >
                <Filter size={20} />
              </Button>
              <Button variant="secondary">
                <Download size={20} />
              </Button>
            </div>
          </div>

          {showFilters && (
            <div className="grid grid-cols-1 md:grid-cols-4 gap-4 p-4 bg-secondary-50 rounded-lg mb-4">
              <Select
                label="Status"
                value={filters.status || ''}
                onChange={(e) => setFilters({ ...filters, status: e.target.value || undefined })}
                options={[
                  { value: 'pending', label: 'Pending' },
                  { value: 'verified', label: 'Verified' },
                  { value: 'assigned', label: 'Assigned' },
                  { value: 'closed', label: 'Closed' }
                ]}
              />
              <Select
                label="Incident Type"
                value={filters.incident_type || ''}
                onChange={(e) => setFilters({ ...filters, incident_type: e.target.value || undefined })}
                options={incidentTypeOptions}
              />
              <div className="flex items-end">
                <Button
                  variant="secondary"
                  onClick={() => setFilters({})}
                  className="w-full"
                >
                  Clear Filters
                </Button>
              </div>
            </div>
          )}

          {/* Table */}
          {isLoading ? (
            <PageLoader />
          ) : (
            <>
              <div className="overflow-x-auto">
                <table className="w-full">
                  <thead>
                    <tr className="border-b border-secondary-200">
                      <th className="table-header">FIR Number</th>
                      <th className="table-header">Type</th>
                      <th className="table-header">Location</th>
                      <th className="table-header">Reporter</th>
                      <th className="table-header">Date</th>
                      <th className="table-header">Status</th>
                      <th className="table-header">Actions</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-secondary-100">
                    {firs.length === 0 ? (
                      <tr>
                        <td colSpan={7} className="table-cell text-center py-12">
                          <EmptyState
                            icon={<FileText size={32} />}
                            title="No FIRs found"
                            description="Create your first FIR to get started"
                            action={
                              <Button onClick={() => setShowCreateModal(true)}>
                                <Plus size={20} />
                                <span className="ml-2">New FIR</span>
                              </Button>
                            }
                          />
                        </td>
                      </tr>
                    ) : (
                      firs.map((fir) => (
                        <tr key={fir.fir_id} className="hover:bg-secondary-50">
                          <td className="table-cell">
                            <Link
                              to={`/fir/${fir.fir_id}`}
                              className="font-medium text-primary-600 hover:text-primary-700"
                            >
                              {fir.fir_number}
                            </Link>
                          </td>
                          <td className="table-cell">
                            <span className={`badge ${getIncidentTypeColor(fir.incident_type)}`}>
                              {formatIncidentType(fir.incident_type)}
                            </span>
                          </td>
                          <td className="table-cell max-w-xs truncate">
                            {fir.incident_location}
                          </td>
                          <td className="table-cell">{fir.reporter_name}</td>
                          <td className="table-cell text-secondary-500">
                            {formatDate(fir.incident_date)}
                          </td>
                          <td className="table-cell">
                            <span className={`badge ${getStatusColor(fir.status)}`}>
                              {formatStatus(fir.status)}
                            </span>
                          </td>
                          <td className="table-cell">
                            <div className="flex items-center gap-2">
                              <button
                                onClick={() => openDetailModal(fir)}
                                className="p-1 hover:bg-secondary-100 rounded"
                                title="View Details"
                              >
                                <Eye size={18} className="text-secondary-500" />
                              </button>
                              {!fir.is_verified && fir.status !== 'closed' && (
                                <button
                                  onClick={() => handleVerifyFIR(fir.fir_id, true)}
                                  className="p-1 hover:bg-green-100 rounded"
                                  title="Verify"
                                >
                                  <CheckCircle size={18} className="text-green-500" />
                                </button>
                              )}
                              {fir.status !== 'closed' && (
                                <button
                                  onClick={() => handleCloseFIR(fir.fir_id)}
                                  className="p-1 hover:bg-red-100 rounded"
                                  title="Close"
                                >
                                  <XCircle size={18} className="text-red-500" />
                                </button>
                              )}
                            </div>
                          </td>
                        </tr>
                      ))
                    )}
                  </tbody>
                </table>
              </div>

              {/* Pagination */}
              {pagination.total_pages > 1 && (
                <div className="flex items-center justify-between mt-4 pt-4 border-t border-secondary-200">
                  <p className="text-sm text-secondary-500">
                    Showing {(pagination.page - 1) * pagination.per_page + 1} to{' '}
                    {Math.min(pagination.page * pagination.per_page, pagination.total)} of{' '}
                    {pagination.total} FIRs
                  </p>
                  <div className="flex items-center gap-2">
                    <Button
                      variant="secondary"
                      size="sm"
                      onClick={() => setPage(pagination.page - 1)}
                      disabled={pagination.page === 1}
                    >
                      <ChevronLeft size={16} />
                    </Button>
                    <span className="text-sm px-3">
                      Page {pagination.page} of {pagination.total_pages}
                    </span>
                    <Button
                      variant="secondary"
                      size="sm"
                      onClick={() => setPage(pagination.page + 1)}
                      disabled={pagination.page === pagination.total_pages}
                    >
                      <ChevronRight size={16} />
                    </Button>
                  </div>
                </div>
              )}
            </>
          )}
        </Card>
      </div>

      {/* Create FIR Modal */}
      <Modal
        isOpen={showCreateModal}
        onClose={() => setShowCreateModal(false)}
        title="Create New FIR"
        size="xl"
      >
        <form onSubmit={(e) => { e.preventDefault(); handleCreateFIR(); }} className="space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <Select
              label="Incident Type *"
              value={newFIR.incident_type}
              onChange={(e) => setNewFIR({ ...newFIR, incident_type: e.target.value })}
              options={incidentTypeOptions}
              required
            />
            <Input
              label="Incident Date *"
              type="date"
              value={newFIR.incident_date}
              onChange={(e) => setNewFIR({ ...newFIR, incident_date: e.target.value })}
              required
            />
          </div>

          <Textarea
            label="Incident Description *"
            value={newFIR.incident_description}
            onChange={(e) => setNewFIR({ ...newFIR, incident_description: e.target.value })}
            placeholder="Describe the incident in detail..."
            required
          />

          <Input
            label="Incident Location *"
            value={newFIR.incident_location}
            onChange={(e) => setNewFIR({ ...newFIR, incident_location: e.target.value })}
            placeholder="Enter the location of incident"
            required
          />

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <Input
              label="Reporter Name *"
              value={newFIR.reporter_name}
              onChange={(e) => setNewFIR({ ...newFIR, reporter_name: e.target.value })}
              placeholder="Name of the person reporting"
              required
            />
            <Input
              label="Reporter Phone"
              type="tel"
              value={newFIR.reporter_phone || ''}
              onChange={(e) => setNewFIR({ ...newFIR, reporter_phone: e.target.value })}
              placeholder="Contact number"
            />
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <Input
              label="City"
              value={newFIR.city || ''}
              onChange={(e) => setNewFIR({ ...newFIR, city: e.target.value })}
              placeholder="City"
            />
            <Input
              label="District"
              value={newFIR.district || ''}
              onChange={(e) => setNewFIR({ ...newFIR, district: e.target.value })}
              placeholder="District"
            />
          </div>

          <Textarea
            label="Reporter Address"
            value={newFIR.reporter_address || ''}
            onChange={(e) => setNewFIR({ ...newFIR, reporter_address: e.target.value })}
            placeholder="Full address of the reporter"
          />

          <div className="flex justify-end gap-3 pt-4 border-t">
            <Button variant="secondary" onClick={() => setShowCreateModal(false)}>
              Cancel
            </Button>
            <Button type="submit" isLoading={isLoading}>
              Create FIR
            </Button>
          </div>
        </form>
      </Modal>

      {/* FIR Detail Modal */}
      <Modal
        isOpen={showDetailModal}
        onClose={() => setShowDetailModal(false)}
        title={`FIR Details - ${selectedFIR?.fir_number}`}
        size="lg"
      >
        {selectedFIR && (
          <div className="space-y-4">
            <div className="grid grid-cols-2 gap-4">
              <div>
                <p className="text-sm text-secondary-500">Incident Type</p>
                <span className={`badge ${getIncidentTypeColor(selectedFIR.incident_type)} mt-1`}>
                  {formatIncidentType(selectedFIR.incident_type)}
                </span>
              </div>
              <div>
                <p className="text-sm text-secondary-500">Status</p>
                <span className={`badge ${getStatusColor(selectedFIR.status)} mt-1`}>
                  {formatStatus(selectedFIR.status)}
                </span>
              </div>
              <div>
                <p className="text-sm text-secondary-500">Incident Date</p>
                <p className="font-medium">{formatDate(selectedFIR.incident_date)}</p>
              </div>
              <div>
                <p className="text-sm text-secondary-500">Reported</p>
                <p className="font-medium">{formatDate(selectedFIR.created_at)}</p>
              </div>
            </div>

            <div>
              <p className="text-sm text-secondary-500 mb-1">Location</p>
              <div className="flex items-center gap-2 text-secondary-700">
                <MapPin size={16} />
                <span>{selectedFIR.incident_location}</span>
              </div>
              {selectedFIR.city && <p className="text-secondary-500 ml-6">{selectedFIR.city}, {selectedFIR.district}</p>}
            </div>

            <div>
              <p className="text-sm text-secondary-500 mb-1">Description</p>
              <p className="text-secondary-700">{selectedFIR.incident_description}</p>
            </div>

            <div className="grid grid-cols-2 gap-4 pt-4 border-t">
              <div>
                <p className="text-sm text-secondary-500">Reporter</p>
                <p className="font-medium">{selectedFIR.reporter_name}</p>
                {selectedFIR.reporter_phone && (
                  <div className="flex items-center gap-1 text-secondary-500 mt-1">
                    <Phone size={14} />
                    <span className="text-sm">{selectedFIR.reporter_phone}</span>
                  </div>
                )}
              </div>
              <div>
                <p className="text-sm text-secondary-500">Verified</p>
                <p className="font-medium">
                  {selectedFIR.is_verified ? 'Yes' : 'No'}
                  {selectedFIR.verified_at && ` - ${formatDate(selectedFIR.verified_at)}`}
                </p>
              </div>
            </div>
          </div>
        )}
      </Modal>
    </Layout>
  );
}
