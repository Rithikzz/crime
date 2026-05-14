export interface User {
  user_id: number;
  username: string;
  email: string;
  first_name: string;
  last_name: string;
  phone?: string;
  badge_number?: string;
  is_active: boolean;
  is_verified: boolean;
  last_login_at?: string;
  created_at: string;
  updated_at?: string;
  role: Role;
  department?: Department;
}

export interface Role {
  role_id: number;
  role_name: string;
  description?: string;
  permissions: string;
}

export interface Department {
  department_id: number;
  department_name: string;
  description?: string;
  location?: string;
  contact_number?: string;
  is_active: boolean;
}

export interface FIR {
  fir_id: number;
  fir_number: string;
  incident_type: string;
  incident_date: string;
  incident_time?: string;
  incident_description: string;
  incident_location: string;
  city?: string;
  district?: string;
  pincode?: string;
  latitude?: string;
  longitude?: string;
  reporter_name: string;
  reporter_phone?: string;
  reporter_email?: string;
  reporter_address?: string;
  reporter_relationship?: string;
  reporting_station?: string;
  status: string;
  is_verified: boolean;
  verified_by?: number;
  verified_at?: string;
  verification_notes?: string;
  case_id?: number;
  created_at: string;
  updated_at?: string;
}

export interface Case {
  case_id: number;
  case_number: string;
  title: string;
  description?: string;
  case_type: string;
  case_status: string;
  case_priority: string;
  fir_number?: string;
  fir_date?: string;
  incident_location?: string;
  city?: string;
  district?: string;
  latitude?: number;
  longitude?: number;
  incident_date?: string;
  incident_time?: string;
  court_name?: string;
  court_case_number?: string;
  judge_name?: string;
  hearing_date?: string;
  verdict?: string;
  closure_date?: string;
  closure_notes?: string;
  created_by: number;
  assigned_officer_id?: number;
  department_id?: number;
  created_at: string;
  updated_at?: string;
  created_by_user?: UserBrief;
  assigned_officer?: UserBrief;
  department?: Department;
}

export interface UserBrief {
  user_id: number;
  username: string;
  first_name: string;
  last_name: string;
  badge_number?: string;
}

export interface CaseNote {
  note_id: number;
  case_id: number;
  officer_id: number;
  title?: string;
  content: string;
  note_type: string;
  is_confidential: boolean;
  created_at: string;
  updated_at?: string;
}

export interface CaseTimeline {
  timeline_id: number;
  case_id: number;
  officer_id?: number;
  action_type: string;
  description?: string;
  entity_type?: string;
  entity_id?: number;
  created_at: string;
}

export interface DashboardStats {
  total_cases: number;
  open_cases: number;
  under_investigation_cases: number;
  awaiting_trial_cases: number;
  closed_cases: number;
  total_firs: number;
  pending_firs: number;
  total_criminals: number;
  repeat_offenders: number;
  total_evidence: number;
  pending_evidence: number;
}

export interface PaginatedResponse<T> {
  success: boolean;
  data: T[];
  meta: {
    page: number;
    per_page: number;
    total: number;
    total_pages: number;
  };
  message: string;
}

export interface ApiResponse<T = unknown> {
  success: boolean;
  message: string;
  data?: T;
}

export interface LoginCredentials {
  username: string;
  password: string;
}

export interface FIRCreate {
  incident_type: string;
  incident_date: string;
  incident_time?: string;
  incident_description: string;
  incident_location: string;
  city?: string;
  district?: string;
  pincode?: string;
  latitude?: string;
  longitude?: string;
  reporter_name: string;
  reporter_phone?: string;
  reporter_email?: string;
  reporter_address?: string;
  reporter_relationship?: string;
  reporting_station?: string;
}

export interface CaseCreate {
  title: string;
  description?: string;
  case_type: string;
  case_priority: string;
  incident_location?: string;
  city?: string;
  district?: string;
  latitude?: number;
  longitude?: number;
  incident_date?: string;
  incident_time?: string;
  assigned_officer_id?: number;
  department_id?: number;
  court_name?: string;
  court_case_number?: string;
  judge_name?: string;
  hearing_date?: string;
  fir_number?: string;
  fir_date?: string;
}

export interface CrimeByType {
  case_type: string;
  count: number;
  percentage: number;
}

export interface CaseStatusDistribution {
  status: string;
  count: number;
  percentage: number;
}

export interface MonthlyTrend {
  month: string;
  cases: number;
  firs: number;
}
