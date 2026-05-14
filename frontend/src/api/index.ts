import api from './client';
import type {
  LoginCredentials,
  PaginatedResponse,
  FIR,
  FIRCreate,
  Case,
  CaseCreate,
  DashboardStats,
  CrimeByType,
  CaseStatusDistribution,
  MonthlyTrend,
  User,
  Department,
  UserBrief,
  CaseNote,
  CaseTimeline,
  ApiResponse
} from '@/types';

export const authApi = {
  login: async (credentials: LoginCredentials) => {
    const formData = new URLSearchParams();
    formData.append('username', credentials.username);
    formData.append('password', credentials.password);
    
    const response = await api.post('/auth/login', formData, {
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' }
    });
    return response.data;
  },

  getMe: async () => {
    const response = await api.get('/auth/me');
    return response.data;
  },

  logout: async () => {
    const response = await api.post('/auth/logout');
    return response.data;
  },

  changePassword: async (currentPassword: string, newPassword: string) => {
    const response = await api.post('/auth/change-password', {
      current_password: currentPassword,
      new_password: newPassword
    });
    return response.data;
  }
};

export const dashboardApi = {
  getStats: async (): Promise<DashboardStats> => {
    const response = await api.get('/dashboard/stats');
    return response.data;
  },

  getRecentCases: async (limit = 5): Promise<Case[]> => {
    const response = await api.get('/dashboard/recent-cases', { params: { limit } });
    return response.data.data;
  },

  getRecentFIRs: async (limit = 5): Promise<FIR[]> => {
    const response = await api.get('/dashboard/recent-firs', { params: { limit } });
    return response.data.data;
  },

  getCrimeByType: async (): Promise<CrimeByType[]> => {
    const response = await api.get('/dashboard/crime-by-type');
    return response.data;
  },

  getCaseStatusDistribution: async (): Promise<CaseStatusDistribution[]> => {
    const response = await api.get('/dashboard/case-status-distribution');
    return response.data;
  },

  getMonthlyTrends: async (months = 6): Promise<MonthlyTrend[]> => {
    const response = await api.get('/dashboard/monthly-trends', { params: { months } });
    return response.data;
  },

  getClearanceRate: async () => {
    const response = await api.get('/dashboard/clearance-rate');
    return response.data;
  }
};

export const firApi = {
  list: async (params?: {
    page?: number;
    per_page?: number;
    search?: string;
    status?: string;
    incident_type?: string;
    is_verified?: boolean;
  }): Promise<PaginatedResponse<FIR>> => {
    const response = await api.get('/fir', { params });
    return response.data;
  },

  get: async (id: number): Promise<FIR> => {
    const response = await api.get(`/fir/${id}`);
    return response.data;
  },

  create: async (data: FIRCreate): Promise<FIR> => {
    const response = await api.post('/fir', data);
    return response.data;
  },

  update: async (id: number, data: Partial<FIRCreate>): Promise<FIR> => {
    const response = await api.put(`/fir/${id}`, data);
    return response.data;
  },

  verify: async (id: number, isVerified: boolean, notes?: string) => {
    const response = await api.patch(`/fir/${id}/verify`, {
      is_verified: isVerified,
      verification_notes: notes
    });
    return response.data;
  },

  close: async (id: number) => {
    const response = await api.patch(`/fir/${id}/close`);
    return response.data;
  }
};

export const casesApi = {
  list: async (params?: {
    page?: number;
    per_page?: number;
    search?: string;
    case_status?: string;
    case_type?: string;
    case_priority?: string;
    assigned_officer_id?: number;
    department_id?: number;
  }): Promise<PaginatedResponse<Case>> => {
    const response = await api.get('/cases', { params });
    return response.data;
  },

  get: async (id: number): Promise<Case> => {
    const response = await api.get(`/cases/${id}`);
    return response.data;
  },

  create: async (data: CaseCreate): Promise<Case> => {
    const response = await api.post('/cases', data);
    return response.data;
  },

  update: async (id: number, data: Partial<CaseCreate>): Promise<Case> => {
    const response = await api.put(`/cases/${id}`, data);
    return response.data;
  },

  updateStatus: async (id: number, status: string, closureNotes?: string) => {
    const response = await api.patch(`/cases/${id}/status`, {
      case_status: status,
      closure_notes: closureNotes
    });
    return response.data;
  },

  updatePriority: async (id: number, priority: string) => {
    const response = await api.patch(`/cases/${id}/priority`, {
      case_priority: priority
    });
    return response.data;
  },

  assign: async (id: number, officerId: number, notes?: string) => {
    const response = await api.post(`/cases/${id}/assign`, {
      assigned_officer_id: officerId,
      notes
    });
    return response.data;
  },

  close: async (id: number, verdict: string, closureNotes?: string) => {
    const response = await api.post(`/cases/${id}/close`, {
      verdict,
      closure_notes: closureNotes
    });
    return response.data;
  },

  getNotes: async (caseId: number): Promise<CaseNote[]> => {
    const response = await api.get(`/cases/${caseId}/notes`);
    return response.data;
  },

  addNote: async (caseId: number, note: { title?: string; content: string; note_type?: string; is_confidential?: boolean }) => {
    const response = await api.post(`/cases/${caseId}/notes`, {
      ...note,
      case_id: caseId
    });
    return response.data;
  },

  getTimeline: async (caseId: number): Promise<CaseTimeline[]> => {
    const response = await api.get(`/cases/${caseId}/timeline`);
    return response.data;
  },

  getCriminals: async (caseId: number) => {
    const response = await api.get(`/cases/${caseId}/criminals`);
    return response.data;
  }
};

export const usersApi = {
  list: async (params?: {
    page?: number;
    per_page?: number;
    search?: string;
    role_id?: number;
    department_id?: number;
    is_active?: boolean;
  }): Promise<PaginatedResponse<User>> => {
    const response = await api.get('/users', { params });
    return response.data;
  },

  get: async (id: number): Promise<User> => {
    const response = await api.get(`/users/${id}`);
    return response.data;
  },

  listOfficers: async (): Promise<UserBrief[]> => {
    const response = await api.get('/users', { 
      params: { per_page: 100, is_active: true }
    });
    return response.data.data;
  }
};

export const departmentsApi = {
  list: async (): Promise<Department[]> => {
    const response = await api.get('/departments');
    return response.data;
  }
};

export default api;
