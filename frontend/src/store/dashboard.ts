import { create } from 'zustand';
import { Case, DashboardStats, CrimeStats, CaseStatusDistribution } from '@/types';
import { dashboardApi, analyticsApi, casesApi } from '@/api';

interface DashboardState {
  stats: DashboardStats | null;
  recentCases: Case[];
  pendingActions: Array<{ type: string; title: string; priority: string }>;
  crimeByType: CrimeStats[];
  caseStatusDistribution: CaseStatusDistribution[];
  isLoading: boolean;
  fetchStats: () => Promise<void>;
  fetchRecentCases: () => Promise<void>;
  fetchPendingActions: () => Promise<void>;
  fetchCrimeByType: () => Promise<void>;
  fetchCaseStatusDistribution: () => Promise<void>;
}

export const useDashboardStore = create<DashboardState>((set) => ({
  stats: null,
  recentCases: [],
  pendingActions: [],
  crimeByType: [],
  caseStatusDistribution: [],
  isLoading: false,

  fetchStats: async () => {
    set({ isLoading: true });
    try {
      const response = await dashboardApi.getStats();
      set({ stats: response.data, isLoading: false });
    } catch (error) {
      set({ isLoading: false });
      throw error;
    }
  },

  fetchRecentCases: async () => {
    try {
      const response = await dashboardApi.getRecentCases(5);
      set({ recentCases: response.data });
    } catch (error) {
      console.error('Failed to fetch recent cases:', error);
    }
  },

  fetchPendingActions: async () => {
    try {
      const response = await dashboardApi.getPendingActions();
      set({ pendingActions: response.data });
    } catch (error) {
      console.error('Failed to fetch pending actions:', error);
    }
  },

  fetchCrimeByType: async () => {
    try {
      const response = await analyticsApi.getCrimeByType();
      set({ crimeByType: response.data });
    } catch (error) {
      console.error('Failed to fetch crime stats:', error);
    }
  },

  fetchCaseStatusDistribution: async () => {
    try {
      const response = await analyticsApi.getCaseStatusDistribution();
      set({ caseStatusDistribution: response.data });
    } catch (error) {
      console.error('Failed to fetch case status distribution:', error);
    }
  },
}));
