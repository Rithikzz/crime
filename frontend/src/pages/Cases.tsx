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
  FolderKanban,
  MapPin,
  Calendar,
  User,
  FileText
} from 'lucide-react';
import { Layout } from '@/components/layout/Layout';
import { Button, Card, Badge, Input, Select, Modal, Textarea, PageLoader, EmptyState } from '@/components/ui';
import { useCaseStore } from '@/store/caseStore';
import { departmentsApi, usersApi } from '@/api';
import { formatDate, formatStatus, getStatusColor, getPriorityColor, timeAgo } from '@/utils/helpers';
import type { CaseCreate, Department, UserBrief } from '@/types';
import toast from 'react-hot-toast';

const caseTypeOptions = [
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

const priorityOptions = [
  { value: 'low', label: 'Low' },
  { value: 'medium', label: 'Medium' },
  { value: 'high', label: 'High' },
  { value: 'critical', label: 'Critical' }
];

const statusOptions = [
  { value: 'open', label: 'Open' },
  { value: 'under_investigation', label: 'Under Investigation' },
  { value: 'awaiting_trial', label: 'Awaiting Trial' },
  { value: 'closed', label: 'Closed' }
];

export default function CasesPage() {
  const navigate = useNavigate();
  const {
    cases,
    pagination,
    isLoading,
    filters,
    fetchCases,
    createCase,
    updateCaseStatus,
    setFilters,
    setPage
  } = useCaseStore();

  const [showFilters, setShowFilters] = useState(false);
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [departments, setDepartments] = useState<Department[]>([]);
  const [officers, setOfficers] = useState<UserBrief[]>([]);
  const [searchTerm, setSearchTerm] = useState('');

  const [newCase, setNewCase] = useState<CaseCreate>({
    title: '',
    description: '',
    case_type: 'theft',
    case_priority: 'medium',
    incident_date: new Date().toISOString().split('T')[0]
  });

  useEffect(() => {
    fetchCases();
    fetchDepartments();
    fetchOfficers();
  }, [pagination.page, filters]);

  const fetchDepartments = async () => {
    try {
      const data = await departmentsApi.list();
      setDepartments(data);
    } catch (error) {
      console.error('Failed to fetch departments:', error);
    }
  };

  const fetchOfficers = async () => {
    try {
      const data = await usersApi.listOfficers();
      setOfficers(data);
    } catch (error) {
      console.error('Failed to fetch officers:', error);
    }
  };

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    setFilters({ ...filters, search: searchTerm });
  };

  const handleCreateCase = async () => {
    const title = newCase.title?.trim() || '';
    if (title.length < 5) {
      toast.error('Case title must be at least 5 characters', { id: 'case-create-error' });
      return;
    }

    const caseType = newCase.case_type?.trim() || '';
    if (caseType.length < 2) {
      toast.error('Case type is required', { id: 'case-create-error' });
      return;
    }

    try {
      const createdCase = await createCase({
        ...newCase,
        title,
        case_type: caseType,
      });
      toast.success(`Case ${createdCase.case_number} created successfully`);
      setShowCreateModal(false);
      setNewCase({
        title: '',
        description: '',
        case_type: 'theft',
        case_priority: 'medium',
        incident_date: new Date().toISOString().split('T')[0]
      });
      navigate(`/cases/${createdCase.case_id}`);
    } catch (error: any) {
      const detail = error?.response?.data?.detail;
      const message = Array.isArray(detail)
        ? detail.map((d: any) => d?.msg).filter(Boolean).join(', ')
        : detail || 'Failed to create case';
      toast.error(message, { id: 'case-create-error' });
    }
  };

  const handleUpdateStatus = async (id: number, status: string) => {
    try {
      await updateCaseStatus(id, status);
      toast.success('Case status updated');
      fetchCases();
    } catch {
      toast.error('Failed to update case status');
    }
  };

  return (
    <Layout>
      <div className="space-y-6">
        {/* Header */}
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
          <div>
            <h1 className="text-2xl font-bold text-secondary-900">Cases</h1>
            <p className="text-secondary-500">Manage criminal cases and investigations</p>
          </div>
          <Button onClick={() => setShowCreateModal(true)}>
            <Plus size={20} />
            <span className="ml-2">New Case</span>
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
                  placeholder="Search by case number, title..."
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
                value={filters.case_status || ''}
                onChange={(e) => setFilters({ ...filters, case_status: e.target.value || undefined })}
                options={statusOptions}
              />
              <Select
                label="Priority"
                value={filters.case_priority || ''}
                onChange={(e) => setFilters({ ...filters, case_priority: e.target.value || undefined })}
                options={priorityOptions}
              />
              <Select
                label="Type"
                value={filters.case_type || ''}
                onChange={(e) => setFilters({ ...filters, case_type: e.target.value || undefined })}
                options={caseTypeOptions}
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
                      <th className="table-header">Case Number</th>
                      <th className="table-header">Title</th>
                      <th className="table-header">Type</th>
                      <th className="table-header">Priority</th>
                      <th className="table-header">Status</th>
                      <th className="table-header">Assigned To</th>
                      <th className="table-header">Created</th>
                      <th className="table-header">Actions</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-secondary-100">
                    {cases.length === 0 ? (
                      <tr>
                        <td colSpan={8} className="table-cell text-center py-12">
                          <EmptyState
                            icon={<FolderKanban size={32} />}
                            title="No cases found"
                            description="Create your first case to get started"
                            action={
                              <Button onClick={() => setShowCreateModal(true)}>
                                <Plus size={20} />
                                <span className="ml-2">New Case</span>
                              </Button>
                            }
                          />
                        </td>
                      </tr>
                    ) : (
                      cases.map((caseItem) => (
                        <tr key={caseItem.case_id} className="hover:bg-secondary-50">
                          <td className="table-cell">
                            <Link
                              to={`/cases/${caseItem.case_id}`}
                              className="font-medium text-primary-600 hover:text-primary-700"
                            >
                              {caseItem.case_number}
                            </Link>
                          </td>
                          <td className="table-cell max-w-xs truncate">
                            {caseItem.title}
                          </td>
                          <td className="table-cell capitalize">
                            {caseItem.case_type.replace('_', ' ')}
                          </td>
                          <td className="table-cell">
                            <span className={`badge ${getPriorityColor(caseItem.case_priority)}`}>
                              {caseItem.case_priority}
                            </span>
                          </td>
                          <td className="table-cell">
                            <span className={`badge ${getStatusColor(caseItem.case_status)}`}>
                              {formatStatus(caseItem.case_status)}
                            </span>
                          </td>
                          <td className="table-cell">
                            {caseItem.assigned_officer ? (
                              <div className="flex items-center gap-2">
                                <div className="w-6 h-6 rounded-full bg-primary-100 flex items-center justify-center">
                                  <span className="text-xs text-primary-600 font-medium">
                                    {caseItem.assigned_officer.first_name[0]}
                                  </span>
                                </div>
                                <span className="truncate max-w-[120px]">
                                  {caseItem.assigned_officer.first_name} {caseItem.assigned_officer.last_name}
                                </span>
                              </div>
                            ) : (
                              <span className="text-secondary-400">Unassigned</span>
                            )}
                          </td>
                          <td className="table-cell text-secondary-500">
                            {timeAgo(caseItem.created_at)}
                          </td>
                          <td className="table-cell">
                            <div className="flex items-center gap-2">
                              <Link
                                to={`/cases/${caseItem.case_id}`}
                                className="p-1 hover:bg-secondary-100 rounded"
                                title="View Details"
                              >
                                <Eye size={18} className="text-secondary-500" />
                              </Link>
                              {caseItem.case_status === 'open' && (
                                <button
                                  onClick={() => handleUpdateStatus(caseItem.case_id, 'under_investigation')}
                                  className="p-1 hover:bg-blue-100 rounded"
                                  title="Start Investigation"
                                >
                                  <CheckCircle size={18} className="text-blue-500" />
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
                    {pagination.total} cases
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

      {/* Create Case Modal */}
      <Modal
        isOpen={showCreateModal}
        onClose={() => setShowCreateModal(false)}
        title="Create New Case"
        size="xl"
      >
        <form onSubmit={(e) => { e.preventDefault(); handleCreateCase(); }} className="space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="md:col-span-2">
              <Input
                label="Case Title *"
                value={newCase.title}
                onChange={(e) => setNewCase({ ...newCase, title: e.target.value })}
                placeholder="Brief title of the case"
                required
              />
            </div>

            <Select
              label="Case Type *"
              value={newCase.case_type}
              onChange={(e) => setNewCase({ ...newCase, case_type: e.target.value })}
              options={caseTypeOptions}
              required
            />

            <Select
              label="Priority *"
              value={newCase.case_priority}
              onChange={(e) => setNewCase({ ...newCase, case_priority: e.target.value })}
              options={priorityOptions}
              required
            />
          </div>

          <Textarea
            label="Description"
            value={newCase.description || ''}
            onChange={(e) => setNewCase({ ...newCase, description: e.target.value })}
            placeholder="Detailed description of the case..."
          />

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <Input
              label="Incident Location"
              value={newCase.incident_location || ''}
              onChange={(e) => setNewCase({ ...newCase, incident_location: e.target.value })}
              placeholder="Location of incident"
            />
            <Input
              label="Incident Date"
              type="date"
              value={newCase.incident_date || ''}
              onChange={(e) => setNewCase({ ...newCase, incident_date: e.target.value })}
            />
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <Select
              label="Department"
              value={newCase.department_id?.toString() || ''}
              onChange={(e) => setNewCase({ ...newCase, department_id: e.target.value ? parseInt(e.target.value) : undefined })}
              options={departments.map(d => ({ value: d.department_id.toString(), label: d.department_name }))}
            />
            <Select
              label="Assign To"
              value={newCase.assigned_officer_id?.toString() || ''}
              onChange={(e) => setNewCase({ ...newCase, assigned_officer_id: e.target.value ? parseInt(e.target.value) : undefined })}
              options={officers.map(o => ({ value: o.user_id.toString(), label: `${o.first_name} ${o.last_name}` }))}
            />
          </div>

          <div className="flex justify-end gap-3 pt-4 border-t">
            <Button variant="secondary" onClick={() => setShowCreateModal(false)}>
              Cancel
            </Button>
            <Button type="submit" isLoading={isLoading}>
              Create Case
            </Button>
          </div>
        </form>
      </Modal>
    </Layout>
  );
}
