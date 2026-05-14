import React, { useEffect, useState } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import {
  ArrowLeft,
  Calendar,
  MapPin,
  User,
  FileText,
  Package,
  Users,
  Clock,
  Edit,
  Printer,
  CheckCircle,
  AlertCircle,
  Plus,
  MessageSquare,
  ChevronDown,
  Send
} from 'lucide-react';
import { Layout } from '@/components/layout/Layout';
import { Button, Card, Badge, Modal, Select, Textarea, PageLoader } from '@/components/ui';
import { useCaseStore } from '@/store/caseStore';
import { usersApi } from '@/api';
import { formatDate, formatDateTime, formatStatus, getStatusColor, getPriorityColor } from '@/utils/helpers';
import type { UserBrief } from '@/types';
import toast from 'react-hot-toast';

type TabType = 'details' | 'evidence' | 'timeline' | 'notes';

export default function CaseDetailPage() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const caseId = parseInt(id || '0');
  
  const {
    currentCase,
    caseNotes,
    caseTimeline,
    isLoading,
    fetchCase,
    fetchCaseNotes,
    fetchCaseTimeline,
    updateCaseStatus,
    updateCasePriority,
    assignCase,
    addCaseNote,
    clearCurrentCase
  } = useCaseStore();

  const [activeTab, setActiveTab] = useState<TabType>('details');
  const [showStatusModal, setShowStatusModal] = useState(false);
  const [showAssignModal, setShowAssignModal] = useState(false);
  const [showNoteModal, setShowNoteModal] = useState(false);
  const [officers, setOfficers] = useState<UserBrief[]>([]);
  const [newNote, setNewNote] = useState({ title: '', content: '', note_type: 'general' });

  useEffect(() => {
    if (caseId) {
      fetchCase(caseId);
      fetchCaseNotes(caseId);
      fetchCaseTimeline(caseId);
      fetchOfficers();
    }
    return () => clearCurrentCase();
  }, [caseId]);

  const fetchOfficers = async () => {
    try {
      const data = await usersApi.listOfficers();
      setOfficers(data);
    } catch (error) {
      console.error('Failed to fetch officers:', error);
    }
  };

  const handleStatusChange = async (newStatus: string) => {
    try {
      await updateCaseStatus(caseId, newStatus);
      toast.success('Case status updated');
      setShowStatusModal(false);
    } catch {
      toast.error('Failed to update status');
    }
  };

  const handlePriorityChange = async (newPriority: string) => {
    try {
      await updateCasePriority(caseId, newPriority);
      toast.success('Case priority updated');
    } catch {
      toast.error('Failed to update priority');
    }
  };

  const handleAssign = async (officerId: number) => {
    try {
      await assignCase(caseId, officerId);
      toast.success('Case assigned successfully');
      setShowAssignModal(false);
    } catch {
      toast.error('Failed to assign case');
    }
  };

  const handleAddNote = async () => {
    try {
      await addCaseNote(caseId, newNote);
      toast.success('Note added successfully');
      setShowNoteModal(false);
      setNewNote({ title: '', content: '', note_type: 'general' });
    } catch {
      toast.error('Failed to add note');
    }
  };

  if (isLoading || !currentCase) {
    return (
      <Layout>
        <PageLoader />
      </Layout>
    );
  }

  const tabs = [
    { id: 'details', label: 'Details', icon: FileText },
    { id: 'evidence', label: 'Evidence', icon: Package },
    { id: 'timeline', label: 'Timeline', icon: Clock },
    { id: 'notes', label: 'Notes', icon: MessageSquare },
  ];

  return (
    <Layout>
      <div className="space-y-6">
        {/* Header */}
        <div className="flex flex-col lg:flex-row lg:items-start lg:justify-between gap-4">
          <div className="flex items-start gap-4">
            <button
              onClick={() => navigate('/cases')}
              className="p-2 hover:bg-secondary-100 rounded-lg"
            >
              <ArrowLeft size={20} />
            </button>
            <div>
              <div className="flex items-center gap-3 flex-wrap">
                <h1 className="text-2xl font-bold text-secondary-900">
                  {currentCase.case_number}
                </h1>
                <span className={`badge ${getStatusColor(currentCase.case_status)}`}>
                  {formatStatus(currentCase.case_status)}
                </span>
                <span className={`badge ${getPriorityColor(currentCase.case_priority)}`}>
                  {currentCase.case_priority}
                </span>
              </div>
              <p className="text-secondary-500 mt-1">{currentCase.title}</p>
            </div>
          </div>

          <div className="flex flex-wrap gap-2">
            <Button variant="secondary" onClick={() => setShowAssignModal(true)}>
              <User size={18} />
              <span className="ml-2">Assign</span>
            </Button>
            <Button variant="secondary" onClick={() => setShowStatusModal(true)}>
              <Edit size={18} />
              <span className="ml-2">Update Status</span>
            </Button>
            <Button variant="secondary">
              <Printer size={18} />
            </Button>
          </div>
        </div>

        {/* Content */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Main Content */}
          <div className="lg:col-span-2 space-y-6">
            {/* Tabs */}
            <Card>
              <div className="flex gap-1 border-b border-secondary-200 overflow-x-auto">
                {tabs.map((tab) => (
                  <button
                    key={tab.id}
                    onClick={() => setActiveTab(tab.id as TabType)}
                    className={`flex items-center gap-2 px-4 py-3 text-sm font-medium border-b-2 whitespace-nowrap transition-colors ${
                      activeTab === tab.id
                        ? 'border-primary-600 text-primary-600'
                        : 'border-transparent text-secondary-500 hover:text-secondary-700'
                    }`}
                  >
                    <tab.icon size={18} />
                    {tab.label}
                  </button>
                ))}
              </div>

              <div className="p-6">
                {activeTab === 'details' && (
                  <div className="space-y-6">
                    <div className="grid grid-cols-2 gap-6">
                      <div>
                        <h3 className="text-sm font-medium text-secondary-500 mb-2">Case Information</h3>
                        <div className="space-y-2">
                          <div className="flex justify-between">
                            <span className="text-secondary-500">Type</span>
                            <span className="font-medium capitalize">{currentCase.case_type.replace('_', ' ')}</span>
                          </div>
                          <div className="flex justify-between">
                            <span className="text-secondary-500">Priority</span>
                            <select
                              value={currentCase.case_priority}
                              onChange={(e) => handlePriorityChange(e.target.value)}
                              className="text-sm font-medium border-none bg-transparent cursor-pointer"
                            >
                              <option value="low">Low</option>
                              <option value="medium">Medium</option>
                              <option value="high">High</option>
                              <option value="critical">Critical</option>
                            </select>
                          </div>
                          <div className="flex justify-between">
                            <span className="text-secondary-500">Created</span>
                            <span className="font-medium">{formatDateTime(currentCase.created_at)}</span>
                          </div>
                          {currentCase.incident_date && (
                            <div className="flex justify-between">
                              <span className="text-secondary-500">Incident Date</span>
                              <span className="font-medium">{formatDate(currentCase.incident_date)}</span>
                            </div>
                          )}
                        </div>
                      </div>
                      <div>
                        <h3 className="text-sm font-medium text-secondary-500 mb-2">Location</h3>
                        <div className="space-y-2">
                          {currentCase.incident_location && (
                            <div className="flex items-start gap-2">
                              <MapPin size={16} className="text-secondary-400 mt-0.5" />
                              <span>{currentCase.incident_location}</span>
                            </div>
                          )}
                          {currentCase.city && (
                            <p className="text-secondary-500">{currentCase.city}, {currentCase.district}</p>
                          )}
                        </div>
                      </div>
                    </div>

                    {currentCase.description && (
                      <div>
                        <h3 className="text-sm font-medium text-secondary-500 mb-2">Description</h3>
                        <p className="text-secondary-700">{currentCase.description}</p>
                      </div>
                    )}

                    {currentCase.verdict && (
                      <div>
                        <h3 className="text-sm font-medium text-secondary-500 mb-2">Verdict</h3>
                        <p className="text-secondary-700">{currentCase.verdict}</p>
                      </div>
                    )}

                    {currentCase.closure_notes && (
                      <div>
                        <h3 className="text-sm font-medium text-secondary-500 mb-2">Closure Notes</h3>
                        <p className="text-secondary-700">{currentCase.closure_notes}</p>
                      </div>
                    )}
                  </div>
                )}

                {activeTab === 'evidence' && (
                  <div className="text-center py-12">
                    <Package size={48} className="mx-auto text-secondary-300 mb-4" />
                    <p className="text-secondary-500 mb-4">No evidence items added yet</p>
                    <Button>
                      <Plus size={18} />
                      <span className="ml-2">Add Evidence</span>
                    </Button>
                  </div>
                )}

                {activeTab === 'timeline' && (
                  <div className="space-y-4">
                    {caseTimeline.length === 0 ? (
                      <p className="text-center text-secondary-500 py-8">No timeline events</p>
                    ) : (
                      caseTimeline.map((event) => (
                        <div key={event.timeline_id} className="flex gap-4">
                          <div className="w-2 h-2 mt-2 rounded-full bg-primary-500" />
                          <div className="flex-1 pb-4 border-b border-secondary-100 last:border-0">
                            <div className="flex items-center justify-between">
                              <span className="font-medium">{event.action_type.replace('_', ' ')}</span>
                              <span className="text-sm text-secondary-500">{formatDateTime(event.created_at)}</span>
                            </div>
                            {event.description && (
                              <p className="text-secondary-600 mt-1">{event.description}</p>
                            )}
                          </div>
                        </div>
                      ))
                    )}
                  </div>
                )}

                {activeTab === 'notes' && (
                  <div className="space-y-4">
                    <div className="flex justify-end">
                      <Button onClick={() => setShowNoteModal(true)}>
                        <Plus size={18} />
                        <span className="ml-2">Add Note</span>
                      </Button>
                    </div>
                    {caseNotes.length === 0 ? (
                      <p className="text-center text-secondary-500 py-8">No notes added yet</p>
                    ) : (
                      caseNotes.map((note) => (
                        <div key={note.note_id} className="p-4 bg-secondary-50 rounded-lg">
                          <div className="flex items-center justify-between mb-2">
                            <span className="font-medium">{note.title || 'Note'}</span>
                            <span className="text-sm text-secondary-500">{formatDateTime(note.created_at)}</span>
                          </div>
                          <p className="text-secondary-600">{note.content}</p>
                          {note.is_confidential && (
                            <span className="badge badge-warning mt-2">Confidential</span>
                          )}
                        </div>
                      ))
                    )}
                  </div>
                )}
              </div>
            </Card>
          </div>

          {/* Sidebar */}
          <div className="space-y-6">
            {/* Case Info Card */}
            <Card>
              <h3 className="font-semibold mb-4">Case Details</h3>
              <div className="space-y-4">
                <div>
                  <p className="text-sm text-secondary-500">Created By</p>
                  <div className="flex items-center gap-2 mt-1">
                    <div className="w-8 h-8 rounded-full bg-primary-100 flex items-center justify-center">
                      <span className="text-xs text-primary-600 font-medium">
                        {currentCase.created_by_user?.first_name?.[0]}
                      </span>
                    </div>
                    <span className="font-medium">
                      {currentCase.created_by_user?.first_name} {currentCase.created_by_user?.last_name}
                    </span>
                  </div>
                </div>

                <div>
                  <p className="text-sm text-secondary-500">Assigned To</p>
                  {currentCase.assigned_officer ? (
                    <div className="flex items-center gap-2 mt-1">
                      <div className="w-8 h-8 rounded-full bg-primary-100 flex items-center justify-center">
                        <span className="text-xs text-primary-600 font-medium">
                          {currentCase.assigned_officer.first_name[0]}
                        </span>
                      </div>
                      <span className="font-medium">
                        {currentCase.assigned_officer.first_name} {currentCase.assigned_officer.last_name}
                      </span>
                    </div>
                  ) : (
                    <button
                      onClick={() => setShowAssignModal(true)}
                      className="text-primary-600 hover:text-primary-700 text-sm mt-1"
                    >
                      Assign Officer
                    </button>
                  )}
                </div>

                {currentCase.department && (
                  <div>
                    <p className="text-sm text-secondary-500">Department</p>
                    <p className="font-medium mt-1">{currentCase.department.department_name}</p>
                  </div>
                )}

                {currentCase.court_name && (
                  <div>
                    <p className="text-sm text-secondary-500">Court</p>
                    <p className="font-medium mt-1">{currentCase.court_name}</p>
                    {currentCase.judge_name && <p className="text-sm text-secondary-500">Judge: {currentCase.judge_name}</p>}
                  </div>
                )}
              </div>
            </Card>

            {/* Quick Stats */}
            <Card>
              <h3 className="font-semibold mb-4">Quick Stats</h3>
              <div className="space-y-3">
                <div className="flex items-center justify-between p-2 bg-secondary-50 rounded">
                  <span className="text-sm text-secondary-600">Evidence Items</span>
                  <span className="font-medium">0</span>
                </div>
                <div className="flex items-center justify-between p-2 bg-secondary-50 rounded">
                  <span className="text-sm text-secondary-600">Suspects</span>
                  <span className="font-medium">0</span>
                </div>
                <div className="flex items-center justify-between p-2 bg-secondary-50 rounded">
                  <span className="text-sm text-secondary-600">Notes</span>
                  <span className="font-medium">{caseNotes.length}</span>
                </div>
                <div className="flex items-center justify-between p-2 bg-secondary-50 rounded">
                  <span className="text-sm text-secondary-600">Timeline Events</span>
                  <span className="font-medium">{caseTimeline.length}</span>
                </div>
              </div>
            </Card>
          </div>
        </div>
      </div>

      {/* Status Update Modal */}
      <Modal
        isOpen={showStatusModal}
        onClose={() => setShowStatusModal(false)}
        title="Update Case Status"
        size="md"
      >
        <div className="space-y-3">
          <button
            onClick={() => handleStatusChange('open')}
            className={`w-full p-4 text-left rounded-lg border-2 ${
              currentCase.case_status === 'open' ? 'border-primary-500 bg-primary-50' : 'border-secondary-200 hover:border-secondary-300'
            }`}
          >
            <span className="font-medium">Open</span>
            <p className="text-sm text-secondary-500">Case has been registered</p>
          </button>
          <button
            onClick={() => handleStatusChange('under_investigation')}
            className={`w-full p-4 text-left rounded-lg border-2 ${
              currentCase.case_status === 'under_investigation' ? 'border-primary-500 bg-primary-50' : 'border-secondary-200 hover:border-secondary-300'
            }`}
          >
            <span className="font-medium">Under Investigation</span>
            <p className="text-sm text-secondary-500">Case is being investigated</p>
          </button>
          <button
            onClick={() => handleStatusChange('awaiting_trial')}
            className={`w-full p-4 text-left rounded-lg border-2 ${
              currentCase.case_status === 'awaiting_trial' ? 'border-primary-500 bg-primary-50' : 'border-secondary-200 hover:border-secondary-300'
            }`}
          >
            <span className="font-medium">Awaiting Trial</span>
            <p className="text-sm text-secondary-500">Case is in court</p>
          </button>
          <button
            onClick={() => handleStatusChange('closed')}
            className={`w-full p-4 text-left rounded-lg border-2 ${
              currentCase.case_status === 'closed' ? 'border-primary-500 bg-primary-50' : 'border-secondary-200 hover:border-secondary-300'
            }`}
          >
            <span className="font-medium">Closed</span>
            <p className="text-sm text-secondary-500">Case has been resolved</p>
          </button>
        </div>
      </Modal>

      {/* Assign Modal */}
      <Modal
        isOpen={showAssignModal}
        onClose={() => setShowAssignModal(false)}
        title="Assign Case"
        size="md"
      >
        <div className="space-y-3 max-h-96 overflow-y-auto">
          {officers.map((officer) => (
            <button
              key={officer.user_id}
              onClick={() => handleAssign(officer.user_id)}
              className="w-full p-4 text-left rounded-lg border border-secondary-200 hover:border-primary-500 hover:bg-primary-50 transition-colors"
            >
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-full bg-primary-100 flex items-center justify-center">
                  <span className="text-primary-600 font-medium">
                    {officer.first_name[0]}{officer.last_name[0]}
                  </span>
                </div>
                <div>
                  <p className="font-medium">{officer.first_name} {officer.last_name}</p>
                  <p className="text-sm text-secondary-500">{officer.badge_number}</p>
                </div>
              </div>
            </button>
          ))}
        </div>
      </Modal>

      {/* Add Note Modal */}
      <Modal
        isOpen={showNoteModal}
        onClose={() => setShowNoteModal(false)}
        title="Add Note"
        size="md"
      >
        <div className="space-y-4">
          <input
            type="text"
            placeholder="Note title (optional)"
            value={newNote.title}
            onChange={(e) => setNewNote({ ...newNote, title: e.target.value })}
            className="input"
          />
          <Textarea
            placeholder="Enter your note..."
            value={newNote.content}
            onChange={(e) => setNewNote({ ...newNote, content: e.target.value })}
            required
          />
          <Select
            label="Note Type"
            value={newNote.note_type}
            onChange={(e) => setNewNote({ ...newNote, note_type: e.target.value })}
            options={[
              { value: 'general', label: 'General' },
              { value: 'observation', label: 'Observation' },
              { value: 'interrogation', label: 'Interrogation' },
              { value: 'field_note', label: 'Field Note' },
              { value: 'meeting', label: 'Meeting' }
            ]}
          />
          <div className="flex justify-end gap-3 pt-4">
            <Button variant="secondary" onClick={() => setShowNoteModal(false)}>
              Cancel
            </Button>
            <Button onClick={handleAddNote} disabled={!newNote.content}>
              <Send size={18} />
              <span className="ml-2">Add Note</span>
            </Button>
          </div>
        </div>
      </Modal>
    </Layout>
  );
}
