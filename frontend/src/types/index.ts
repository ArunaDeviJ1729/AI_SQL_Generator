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
  age?: number | null;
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
  age?: number | null;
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
  category: 'Filtering' | 'Joins' | 'Aggregations' | 'Sorting' | 'Extremes';
  description?: string;
}


export interface DataUsedInfo {
  tables: string[];
  columns: string[];
  tables_count?: number;
  total_rows_returned?: number;
  summary?: string;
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
  answer?: string;
  explanation?: string;
  sql?: string;
  generated_sql?: string;
  execution_time_ms?: number;
  data_used?: DataUsedInfo;
  is_safe?: boolean;
  result?: QueryExecutionResult;
  model?: string;
  error?: string;
}

// ==========================================
// Schema Explorer Types
// ==========================================

export interface ColumnDetail {
  name: string;
  type: string;
  nullable: boolean;
  is_pk: boolean;
  default?: string | null;
}

export interface ForeignKeyDetail {
  constrained_columns: string[];
  referred_table: string;
  referred_columns: string[];
}

export interface TableRelationship {
  from_table: string;
  from_column: string;
  to_table: string;
  to_column: string;
  description: string;
}

export interface TableSchemaDetail {
  name: string;
  row_count: number;
  columns: ColumnDetail[];
  foreign_keys: ForeignKeyDetail[];
  sample_rows?: Record<string, any>[];
}

export interface SchemaDetailedResponse {
  database: string;
  total_tables: number;
  tables: TableSchemaDetail[];
  relationships: TableRelationship[];
}

// ==========================================
// Database Connection Types
// ==========================================

export interface DatabaseConnectionItem {
  id: string;
  connection_name: string;
  db_type: 'postgresql' | 'mysql' | 'sqlite' | 'sqlserver';
  host: string;
  port: number;
  database_name: string;
  username: string;
  ssl: boolean;
  status: 'connected' | 'configured' | 'error';
  latency_ms: number;
  tables_count: number;
  project_id: string;
  project_name: string;
  is_active: boolean;
}

export interface DatabaseConnectionForm {
  db_type: string;
  host: string;
  port: number;
  database_name: string;
  username: string;
  password?: string;
  ssl: boolean;
  timeout_seconds: number;
  project_id?: string;
  connection_name?: string;
}

export interface ConnectionTestResult {
  status: 'success' | 'error';
  connected: boolean;
  message: string;
  latency_ms: number;
  tables_found: number;
  tables: string[];
}

// ==========================================
// Query History Types
// ==========================================

export interface QueryHistoryItem {
  id: string;
  prompt: string;
  sql: string;
  status: 'success' | 'blocked' | 'failed';
  execution_time_ms: number;
  row_count: number;
  data_used: string[];
  answer?: string;
  timestamp: string;
  user_role?: string;
  project_id?: string;
}

// ==========================================
// Security & RBAC Types
// ==========================================

export interface SecurityConfig {
  allowed_tables: string[];
  blocked_tables: string[];
  max_query_limit: number;
  query_timeout_seconds: number;
  read_only_enforced: boolean;
  ast_validator_active: boolean;
  session_readonly_active: boolean;
  forbidden_keywords_count: number;
}

export interface RoleDefinition {
  role: 'Owner' | 'Admin' | 'Analyst' | 'Viewer';
  description: string;
  badge_color: string;
  permissions: string[];
}

// ==========================================
// Monitoring & Observability Types
// ==========================================

export interface MonitoringKpis {
  total_queries: number;
  successful_queries: number;
  blocked_queries: number;
  failed_queries: number;
  success_rate_pct: number;
  avg_latency_ms: number;
  total_tokens_used: number;
  estimated_cost_usd: number;
  active_connections: number;
  introspected_tables: number;
}

export interface HourlyTrafficItem {
  time: string;
  queries: number;
  latency_ms: number;
}

export interface AuditLogItem {
  id: string;
  action: string;
  category: string;
  status: 'success' | 'blocked' | 'error';
  details: string;
  timestamp: string;
  user: string;
  project: string;
}

// ==========================================
// 30-Question Benchmark Types
// ==========================================

export interface BenchmarkQuestion {
  id: string;
  category: 'Filtering' | 'Joins' | 'Aggregations' | 'Extremes' | 'Trends' | 'Security';
  question: string;
  expected_tables: string[];
  description: string;
}

export interface BenchmarkResultItem {
  id: string;
  category: string;
  question: string;
  status: 'PASS' | 'FAIL';
  sql: string;
  execution_time_ms: number;
  row_count: number;
  answer_preview: string;
}

export interface BenchmarkSuiteSummary {
  total_tested: number;
  passed: number;
  failed: number;
  security_blocked: number;
  accuracy_score_pct: number;
}


