import axios from 'axios';
import {
  HealthResponse,
  DatabaseHealthResponse,
  SQLQueryResponse,
  SchemaDetailedResponse,
  DatabaseConnectionItem,
  DatabaseConnectionForm,
  ConnectionTestResult,
  QueryHistoryItem,
  SecurityConfig,
  RoleDefinition,
  MonitoringKpis,
  HourlyTrafficItem,
  AuditLogItem,
  BenchmarkQuestion,
  BenchmarkResultItem,
  BenchmarkSuiteSummary,
} from '../types';

const API_BASE_URL =
  import.meta.env.VITE_API_URL ||
  import.meta.env.VITE_API_BASE_URL ||
  '/api/v1';

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 45000,
});

// ==========================================
// Health Diagnostics
// ==========================================
export const checkHealth = async (): Promise<HealthResponse> => {
  try {
    const [appRes, dbRes] = await Promise.allSettled([
      apiClient.get<HealthResponse>('/health'),
      apiClient.get<DatabaseHealthResponse>('/health/db'),
    ]);

    const appData = appRes.status === 'fulfilled' ? appRes.value.data : null;
    const dbData = dbRes.status === 'fulfilled' ? dbRes.value.data : null;

    const isAppOk = appData?.status === 'ok' || appData?.status === 'healthy';
    const isDbOk = dbData?.status === 'ok';

    return {
      status: isAppOk && isDbOk ? 'healthy' : isAppOk ? 'ok' : 'degraded',
      service: appData?.service || 'AI SQL Assistant API',
      version: appData?.version || '1.0.0',
      database: dbData
        ? {
            status: dbData.status,
            database: dbData.database,
            host: dbData.host,
            port: dbData.port,
            tables_found: dbData.tables_found,
            tables: dbData.tables,
          }
        : undefined,
      tables_found: dbData?.tables_found,
    };
  } catch {
    return {
      status: 'degraded',
      version: '1.0.0',
    };
  }
};

// ==========================================
// AI Copilot Query Execution
// ==========================================
export const executeNaturalLanguageQuery = async (
  prompt: string
): Promise<SQLQueryResponse> => {
  const response = await apiClient.post<SQLQueryResponse>('/ai/sql', {
    prompt,
  });
  return response.data;
};

// ==========================================
// Schema Explorer & Data Browser
// ==========================================
export const fetchDetailedSchema = async (): Promise<SchemaDetailedResponse> => {
  const response = await apiClient.get<SchemaDetailedResponse>('/schema/detailed');
  return response.data;
};

export const fetchMasterDataset = async (
  search?: string,
  city?: string,
  limit: number = 200
): Promise<{
  total_rows: number;
  columns: string[];
  data: Record<string, any>[];
}> => {
  const response = await apiClient.get('/schema/master-dataset', {
    params: { search, city, limit },
  });
  return response.data;
};

export const fetchTableData = async (
  tableName: string,
  limit: number = 200
): Promise<{
  table: string;
  total_rows: number;
  columns: string[];
  data: Record<string, any>[];
}> => {
  const response = await apiClient.get(`/schema/table-data/${tableName}`, {
    params: { limit },
  });
  return response.data;
};


// ==========================================
// Database Connections
// ==========================================
export const fetchConnections = async (
  projectId?: string
): Promise<{ connections: DatabaseConnectionItem[]; total: number }> => {
  const response = await apiClient.get<{
    connections: DatabaseConnectionItem[];
    total: number;
  }>('/connections', {
    params: { project_id: projectId },
  });
  return response.data;
};

export const testConnection = async (
  form: DatabaseConnectionForm
): Promise<ConnectionTestResult> => {
  const response = await apiClient.post<ConnectionTestResult>(
    '/connections/test',
    form
  );
  return response.data;
};

export const saveConnection = async (
  form: DatabaseConnectionForm
): Promise<{ status: string; connection: DatabaseConnectionItem }> => {
  const response = await apiClient.post<{
    status: string;
    connection: DatabaseConnectionItem;
  }>('/connections', form);
  return response.data;
};

// ==========================================
// Query History
// ==========================================
export const fetchQueryHistory = async (
  status?: string,
  search?: string,
  projectId?: string
): Promise<{ history: QueryHistoryItem[]; total: number }> => {
  const response = await apiClient.get<{
    history: QueryHistoryItem[];
    total: number;
  }>('/queries/history', {
    params: { status, search, project_id: projectId },
  });
  return response.data;
};

export const logQueryHistory = async (item: Partial<QueryHistoryItem>): Promise<void> => {
  try {
    await apiClient.post('/queries/history', item);
  } catch {
    // Non-blocking log attempt
  }
};

export const clearQueryHistory = async (): Promise<void> => {
  await apiClient.delete('/queries/history');
};

// ==========================================
// Security & RBAC
// ==========================================
export const fetchSecurityPermissions = async (): Promise<{
  status: string;
  config: SecurityConfig;
}> => {
  const response = await apiClient.get<{
    status: string;
    config: SecurityConfig;
  }>('/security/permissions');
  return response.data;
};

export const updateSecurityPermissions = async (
  params: Partial<SecurityConfig>
): Promise<{ status: string; config: SecurityConfig }> => {
  const response = await apiClient.post<{
    status: string;
    config: SecurityConfig;
  }>('/security/permissions', params);
  return response.data;
};

export const fetchRbacRoles = async (): Promise<{ roles: RoleDefinition[] }> => {
  const response = await apiClient.get<{ roles: RoleDefinition[] }>('/security/roles');
  return response.data;
};

// ==========================================
// Monitoring & Telemetry
// ==========================================
export const fetchMonitoringMetrics = async (): Promise<{
  kpis: MonitoringKpis;
  hourly_traffic: HourlyTrafficItem[];
}> => {
  const response = await apiClient.get<{
    kpis: MonitoringKpis;
    hourly_traffic: HourlyTrafficItem[];
  }>('/monitoring/metrics');
  return response.data;
};

export const fetchAuditLogs = async (): Promise<{
  audit_logs: AuditLogItem[];
  total: number;
}> => {
  const response = await apiClient.get<{
    audit_logs: AuditLogItem[];
    total: number;
  }>('/monitoring/audit-logs');
  return response.data;
};

// ==========================================
// 30-Question Benchmark Suite
// ==========================================
export const fetchBenchmarkQuestions = async (): Promise<{
  questions: BenchmarkQuestion[];
  total: number;
  categories: string[];
}> => {
  const response = await apiClient.get<{
    questions: BenchmarkQuestion[];
    total: number;
    categories: string[];
  }>('/benchmark/questions');
  return response.data;
};

export const runBenchmarkTests = async (
  questionId?: string
): Promise<{
  summary: BenchmarkSuiteSummary;
  results: BenchmarkResultItem[];
}> => {
  const response = await apiClient.post<{
    summary: BenchmarkSuiteSummary;
    results: BenchmarkResultItem[];
  }>('/benchmark/run', {
    question_id: questionId || null,
  });
  return response.data;
};