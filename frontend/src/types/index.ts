/**
 * TypeScript Type Definitions for AI SQL Assistant
 */

// ==========================================
// Common & Pagination Types
// ==========================================

export interface PaginationMetadata {
  page: number;
  page_size: number;
  total: number;
  total_pages: number;
}

export interface PaginatedResponse<T> {
  data: T[];
  pagination: PaginationMetadata;
}

export interface ApiErrorDetail {
  code: string;
  message: string;
  details?: any;
}

export interface ApiErrorResponse {
  error: ApiErrorDetail;
}

// ==========================================
// Health & System Types
// ==========================================

export interface DatabaseStatus {
  status: 'healthy' | 'unhealthy';
  database_name?: string;
  tables_found?: number;
  details?: string;
}

export interface HealthResponse {
  status: 'ok' | 'healthy' | 'degraded';
  service?: string;
  version: string;
  database?: {
    status: string;
    database: string;
    host: string;
    port: number;
    tables_found: number;
    tables: string[];
  };
  tables_found?: number;
}

export interface DatabaseHealthResponse {
  status: 'ok' | 'unhealthy';
  database: string;
  host: string;
  port: number;
  tables_found: number;
  tables: string[];
  message: string;
  error?: string | null;
}

// ==========================================
// Employee Types
// ==========================================

export interface EmployeeListItem {
  emp_id: number;
  name: string;
  date_of_birth: string;
  qualification?: string | null;
  experience?: number | null;
  mobile_no?: string | null;
  city?: string | null;
  current_salary?: number | null;
}

export interface AddressItem {
  address_id: number;
  emp_id: number;
  city: string;
  state: string;
  country: string;
}

export interface SalaryItem {
  salary_id: number;
  emp_id: number;
  salary_amount: number;
  from_date: string;
  to_date?: string | null;
  is_current: boolean;
}

export interface EmployeeProjectItem {
  project_employee_id: number;
  project_id: number;
  project_name: string;
  from_date: string;
  to_date?: string | null;
  is_active: boolean;
}

export interface EmployeeDetail {
  emp_id: number;
  name: string;
  date_of_birth: string;
  qualification?: string | null;
  experience?: number | null;
  mobile_no?: string | null;
  addresses: AddressItem[];
  salaries: SalaryItem[];
  projects: EmployeeProjectItem[];
}

export interface EmployeeQueryParams {
  page?: number;
  page_size?: number;
  search?: string;
  city?: string;
  sort_by?: 'emp_id' | 'name' | 'experience' | 'date_of_birth';
  sort_order?: 'asc' | 'desc';
}

// ==========================================
// Project Types
// ==========================================

export interface ProjectListItem {
  project_id: number;
  project_name: string;
  from_date: string;
  to_date?: string | null;
  is_active: boolean;
  assigned_employees_count: number;
}

export interface ProjectEmployeeMember {
  project_employee_id: number;
  emp_id: number;
  employee_name: string;
  qualification?: string | null;
  from_date: string;
  to_date?: string | null;
  is_active: boolean;
}

export interface ProjectDetail {
  project_id: number;
  project_name: string;
  from_date: string;
  to_date?: string | null;
  is_active: boolean;
  assigned_employees: ProjectEmployeeMember[];
}

export interface ProjectQueryParams {
  page?: number;
  page_size?: number;
  search?: string;
  is_active?: boolean;
  sort_by?: 'project_id' | 'project_name' | 'from_date' | 'to_date';
  sort_order?: 'asc' | 'desc';
}

// ==========================================
// Salary Types
// ==========================================

export interface SalaryListItem {
  salary_id: number;
  emp_id: number;
  employee_name?: string | null;
  salary_amount: number;
  from_date: string;
  to_date?: string | null;
  is_current: boolean;
}

export interface SalaryQueryParams {
  page?: number;
  page_size?: number;
  min_salary?: number;
  max_salary?: number;
  emp_id?: number;
  is_current?: boolean;
  sort_by?: 'salary_id' | 'salary_amount' | 'from_date' | 'emp_id';
  sort_order?: 'asc' | 'desc';
}

// ==========================================
// Project Assignment Types
// ==========================================

export interface ProjectAssignmentResponse {
  project_employee_id: number;
  project_id: number;
  project_name: string;
  emp_id: number;
  employee_name: string;
  from_date: string;
  to_date?: string | null;
  is_active: boolean;
}

export interface ProjectAssignmentQueryParams {
  page?: number;
  page_size?: number;
  emp_id?: number;
  project_id?: number;
  is_active?: boolean;
  sort_by?: 'project_employee_id' | 'project_id' | 'emp_id' | 'from_date' | 'to_date';
  sort_order?: 'asc' | 'desc';
}

// ==========================================
// AI & Prompt Types (for UI & future steps)
// ==========================================

export interface SamplePrompt {
  id: string;
  title: string;
  prompt: string;
  category: 'Filtering' | 'Joins' | 'Aggregations' | 'Sorting';
  description?: string;
}

export interface QueryExecutionResult {
  columns: string[];
  rows: Record<string, any>[];
  row_count: number;
  execution_time_ms?: number;
}

export interface SQLQueryResponse {
  question?: string;
  prompt?: string;
  sql?: string;
  generated_sql?: string;
  explanation?: string;
  is_safe?: boolean;
  result?: QueryExecutionResult;
  model?: string;
  error?: string;
}
