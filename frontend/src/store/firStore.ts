import { create } from 'zustand';
import type { FIR, FIRCreate } from '@/types';
import { firApi } from '@/api';

interface FIRState {
  firs: FIR[];
  currentFIR: FIR | null;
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
    status?: string;
    incident_type?: string;
    is_verified?: boolean;
  };
  fetchFIRs: (params?: Record<string, unknown>) => Promise<void>;
  fetchFIR: (id: number) => Promise<void>;
  createFIR: (data: FIRCreate) => Promise<FIR>;
  updateFIR: (id: number, data: Partial<FIRCreate>) => Promise<void>;
  verifyFIR: (id: number, isVerified: boolean, notes?: string) => Promise<void>;
  closeFIR: (id: number) => Promise<void>;
  setFilters: (filters: FIRState['filters']) => void;
  setPage: (page: number) => void;
}

export const useFIRStore = create<FIRState>((set, get) => ({
  firs: [],
  currentFIR: null,
  pagination: {
    page: 1,
    per_page: 20,
    total: 0,
    total_pages: 0
  },
  isLoading: false,
  error: null,
  filters: {},

  fetchFIRs: async (params?: Record<string, unknown>) => {
    set({ isLoading: true, error: null });
    try {
      const { filters, pagination } = get();
      const response = await firApi.list({
        ...filters,
        page: pagination.page,
        per_page: pagination.per_page,
        ...params
      });
      set({
        firs: response.data,
        pagination: response.meta,
        isLoading: false
      });
    } catch (error: any) {
      set({
        error: error.response?.data?.detail || 'Failed to fetch FIRs',
        isLoading: false
      });
    }
  },

  fetchFIR: async (id: number) => {
    set({ isLoading: true, error: null });
    try {
      const fir = await firApi.get(id);
      set({ currentFIR: fir, isLoading: false });
    } catch (error: any) {
      set({
        error: error.response?.data?.detail || 'Failed to fetch FIR',
        isLoading: false
      });
    }
  },

  createFIR: async (data: FIRCreate) => {
    set({ isLoading: true, error: null });
    try {
      const fir = await firApi.create(data);
      set({ isLoading: false });
      return fir;
    } catch (error: any) {
      set({
        error: error.response?.data?.detail || 'Failed to create FIR',
        isLoading: false
      });
      throw error;
    }
  },

  updateFIR: async (id: number, data: Partial<FIRCreate>) => {
    set({ isLoading: true, error: null });
    try {
      const fir = await firApi.update(id, data);
      set({ currentFIR: fir, isLoading: false });
    } catch (error: any) {
      set({
        error: error.response?.data?.detail || 'Failed to update FIR',
        isLoading: false
      });
      throw error;
    }
  },

  verifyFIR: async (id: number, isVerified: boolean, notes?: string) => {
    set({ isLoading: true, error: null });
    try {
      const fir = await firApi.verify(id, isVerified, notes);
      set({ currentFIR: fir, isLoading: false });
    } catch (error: any) {
      set({
        error: error.response?.data?.detail || 'Failed to verify FIR',
        isLoading: false
      });
      throw error;
    }
  },

  closeFIR: async (id: number) => {
    set({ isLoading: true, error: null });
    try {
      await firApi.close(id);
      await get().fetchFIRs();
      set({ isLoading: false });
    } catch (error: any) {
      set({
        error: error.response?.data?.detail || 'Failed to close FIR',
        isLoading: false
      });
      throw error;
    }
  },

  setFilters: (filters) => set({ filters }),
  setPage: (page) => set((state) => ({
    pagination: { ...state.pagination, page }
  }))
}));
