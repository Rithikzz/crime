import { create } from 'zustand';
import type { Case, CaseCreate, CaseNote, CaseTimeline } from '@/types';
import { casesApi } from '@/api';

interface CaseState {
  cases: Case[];
  currentCase: Case | null;
  caseNotes: CaseNote[];
  caseTimeline: CaseTimeline[];
  pagination: {
    page: number;
    per_page: number;
    total: number;
    total_pages: number;
  };
  isLoading: boolean;
  error: string | null;
  filters: {
    search?: string;
    case_status?: string;
    case_type?: string;
    case_priority?: string;
    assigned_officer_id?: number;
    department_id?: number;
  };
  fetchCases: (params?: Record<string, unknown>) => Promise<void>;
  fetchCase: (id: number) => Promise<void>;
  createCase: (data: CaseCreate) => Promise<Case>;
  updateCase: (id: number, data: Partial<CaseCreate>) => Promise<void>;
  updateCaseStatus: (id: number, status: string, closureNotes?: string) => Promise<void>;
  updateCasePriority: (id: number, priority: string) => Promise<void>;
  assignCase: (id: number, officerId: number, notes?: string) => Promise<void>;
  closeCase: (id: number, verdict: string, closureNotes?: string) => Promise<void>;
  fetchCaseNotes: (caseId: number) => Promise<void>;
  addCaseNote: (caseId: number, note: { title?: string; content: string; note_type?: string }) => Promise<void>;
  fetchCaseTimeline: (caseId: number) => Promise<void>;
  setFilters: (filters: CaseState['filters']) => void;
  setPage: (page: number) => void;
  clearCurrentCase: () => void;
}

export const useCaseStore = create<CaseState>((set, get) => ({
  cases: [],
  currentCase: null,
  caseNotes: [],
  caseTimeline: [],
  pagination: {
    page: 1,
    per_page: 20,
    total: 0,
    total_pages: 0
  },
  isLoading: false,
  error: null,
  filters: {},

  fetchCases: async (params?: Record<string, unknown>) => {
    set({ isLoading: true, error: null });
    try {
      const { filters, pagination } = get();
      const response = await casesApi.list({
        ...filters,
        page: pagination.page,
        per_page: pagination.per_page,
        ...params
      });
      set({
        cases: response.data,
        pagination: response.meta,
        isLoading: false
      });
    } catch (error: any) {
      set({
        error: error.response?.data?.detail || 'Failed to fetch cases',
        isLoading: false
      });
    }
  },

  fetchCase: async (id: number) => {
    set({ isLoading: true, error: null });
    try {
      const caseData = await casesApi.get(id);
      set({ currentCase: caseData, isLoading: false });
    } catch (error: any) {
      set({
        error: error.response?.data?.detail || 'Failed to fetch case',
        isLoading: false
      });
    }
  },

  createCase: async (data: CaseCreate) => {
    set({ isLoading: true, error: null });
    try {
      const newCase = await casesApi.create(data);
      set({ isLoading: false });
      return newCase;
    } catch (error: any) {
      set({
        error: error.response?.data?.detail || 'Failed to create case',
        isLoading: false
      });
      throw error;
    }
  },

  updateCase: async (id: number, data: Partial<CaseCreate>) => {
    set({ isLoading: true, error: null });
    try {
      const updatedCase = await casesApi.update(id, data);
      set({ currentCase: updatedCase, isLoading: false });
    } catch (error: any) {
      set({
        error: error.response?.data?.detail || 'Failed to update case',
        isLoading: false
      });
      throw error;
    }
  },

  updateCaseStatus: async (id: number, status: string, closureNotes?: string) => {
    set({ isLoading: true, error: null });
    try {
      const updatedCase = await casesApi.updateStatus(id, status, closureNotes);
      set({ currentCase: updatedCase, isLoading: false });
    } catch (error: any) {
      set({
        error: error.response?.data?.detail || 'Failed to update case status',
        isLoading: false
      });
      throw error;
    }
  },

  updateCasePriority: async (id: number, priority: string) => {
    set({ isLoading: true, error: null });
    try {
      const updatedCase = await casesApi.updatePriority(id, priority);
      set({ currentCase: updatedCase, isLoading: false });
    } catch (error: any) {
      set({
        error: error.response?.data?.detail || 'Failed to update case priority',
        isLoading: false
      });
      throw error;
    }
  },

  assignCase: async (id: number, officerId: number, notes?: string) => {
    set({ isLoading: true, error: null });
    try {
      const updatedCase = await casesApi.assign(id, officerId, notes);
      set({ currentCase: updatedCase, isLoading: false });
    } catch (error: any) {
      set({
        error: error.response?.data?.detail || 'Failed to assign case',
        isLoading: false
      });
      throw error;
    }
  },

  closeCase: async (id: number, verdict: string, closureNotes?: string) => {
    set({ isLoading: true, error: null });
    try {
      const updatedCase = await casesApi.close(id, verdict, closureNotes);
      set({ currentCase: updatedCase, isLoading: false });
    } catch (error: any) {
      set({
        error: error.response?.data?.detail || 'Failed to close case',
        isLoading: false
      });
      throw error;
    }
  },

  fetchCaseNotes: async (caseId: number) => {
    try {
      const notes = await casesApi.getNotes(caseId);
      set({ caseNotes: notes });
    } catch (error) {
      console.error('Failed to fetch case notes:', error);
    }
  },

  addCaseNote: async (caseId: number, note: { title?: string; content: string; note_type?: string }) => {
    try {
      await casesApi.addNote(caseId, note);
      await get().fetchCaseNotes(caseId);
    } catch (error) {
      throw error;
    }
  },

  fetchCaseTimeline: async (caseId: number) => {
    try {
      const timeline = await casesApi.getTimeline(caseId);
      set({ caseTimeline: timeline });
    } catch (error) {
      console.error('Failed to fetch case timeline:', error);
    }
  },

  setFilters: (filters) => set({ filters }),
  setPage: (page) => set((state) => ({
    pagination: { ...state.pagination, page }
  })),
  clearCurrentCase: () => set({ currentCase: null, caseNotes: [], caseTimeline: [] })
}));
