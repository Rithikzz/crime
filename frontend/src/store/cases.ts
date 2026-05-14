import { create } from 'zustand';
import { Case, PaginatedResponse } from '@/types';
import { casesApi } from '@/api';

interface CasesState {
  cases: Case[];
  currentCase: Case | null;
  pagination: {
    page: number;
    perPage: number;
    total: number;
    totalPages: number;
  };
  isLoading: boolean;
  filters: {
    search?: string;
    case_status?: string;
    case_type?: string;
    case_priority?: string;
  };
  fetchCases: (params?: Record<string, unknown>) => Promise<void>;
  fetchCase: (id: number) => Promise<void>;
  createCase: (data: Record<string, unknown>) => Promise<Case>;
  updateCase: (id: number, data: Record<string, unknown>) => Promise<void>;
  updateCaseStatus: (id: number, status: string) => Promise<void>;
  updateCasePriority: (id: number, priority: string) => Promise<void>;
  assignCase: (id: number, officerId: number) => Promise<void>;
  closeCase: (id: number, verdict?: string) => Promise<void>;
  setFilters: (filters: CasesState['filters']) => void;
  setPage: (page: number) => void;
}

export const useCasesStore = create<CasesState>((set, get) => ({
  cases: [],
  currentCase: null,
  pagination: {
    page: 1,
    perPage: 20,
    total: 0,
    totalPages: 0,
  },
  isLoading: false,
  filters: {},

  fetchCases: async (params?: Record<string, unknown>) => {
    set({ isLoading: true });
    const { filters, pagination } = get();
    try {
      const response = await casesApi.list({
        ...filters,
        page: pagination.page,
        per_page: pagination.perPage,
        ...params,
      });
      const paginatedResponse = response.data as PaginatedResponse<Case>;
      set({
        cases: paginatedResponse.data,
        pagination: paginatedResponse.meta,
        isLoading: false,
      });
    } catch (error) {
      set({ isLoading: false });
      throw error;
    }
  },

  fetchCase: async (id: number) => {
    set({ isLoading: true });
    try {
      const response = await casesApi.get(id);
      set({ currentCase: response.data, isLoading: false });
    } catch (error) {
      set({ isLoading: false });
      throw error;
    }
  },

  createCase: async (data: Record<string, unknown>) => {
    const response = await casesApi.create(data);
    return response.data;
  },

  updateCase: async (id: number, data: Record<string, unknown>) => {
    const response = await casesApi.update(id, data);
    set({ currentCase: response.data });
  },

  updateCaseStatus: async (id: number, status: string) => {
    const response = await casesApi.updateStatus(id, status);
    set({ currentCase: response.data });
  },

  updateCasePriority: async (id: number, priority: string) => {
    const response = await casesApi.updatePriority(id, priority);
    set({ currentCase: response.data });
  },

  assignCase: async (id: number, officerId: number) => {
    const response = await casesApi.assign(id, officerId);
    set({ currentCase: response.data });
  },

  closeCase: async (id: number, verdict?: string) => {
    const response = await casesApi.close(id, verdict);
    set({ currentCase: response.data });
  },

  setFilters: (filters) => {
    set({ filters });
  },

  setPage: (page) => {
    set((state) => ({
      pagination: { ...state.pagination, page },
    }));
  },
}));
