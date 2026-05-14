import { create } from 'zustand';
import type {
  DashboardStats,
  Case,
  FIR,
  CrimeByType,
  CaseStatusDistribution,
  MonthlyTrend
} from '@/types';
import { dashboardApi } from '@/api';

interface DashboardState {
  stats: DashboardStats | null;
  recentCases: Case[];
  recentFIRs: FIR[];
  crimeByType: CrimeByType[];
  caseStatusDistribution: CaseStatusDistribution[];
  monthlyTrends: MonthlyTrend[];
  clearanceRate: { total_cases: number; closed_cases: number; clearance_rate: number } | null;
  isLoading: boolean;
  error: string | null;
  fetchDashboardData: () => Promise<void>;
}

export const useDashboardStore = create<DashboardState>((set) => ({
  stats: null,
  recentCases: [],
  recentFIRs: [],
  crimeByType: [],
  caseStatusDistribution: [],
  monthlyTrends: [],
  clearanceRate: null,
  isLoading: false,
  error: null,

  fetchDashboardData: async () => {
    set({ isLoading: true, error: null });
    try {
      const [
        stats,
        recentCases,
        recentFIRs,
        crimeByType,
        caseStatusDistribution,
        monthlyTrends,
        clearanceRate
      ] = await Promise.all([
        dashboardApi.getStats(),
        dashboardApi.getRecentCases(5),
        dashboardApi.getRecentFIRs(5),
        dashboardApi.getCrimeByType(),
        dashboardApi.getCaseStatusDistribution(),
        dashboardApi.getMonthlyTrends(6),
        dashboardApi.getClearanceRate()
      ]);

      set({
        stats,
        recentCases,
        recentFIRs,
        crimeByType,
        caseStatusDistribution,
        monthlyTrends,
        clearanceRate,
        isLoading: false
      });
    } catch (error: any) {
      set({
        error: error.response?.data?.detail || 'Failed to fetch dashboard data',
        isLoading: false
      });
    }
  }
}));
