import axios from 'axios';
import { HealthResponse, DatabaseHealthResponse, SQLQueryResponse } from '../types';

const API_BASE_URL =
  import.meta.env.VITE_API_URL ||
  import.meta.env.VITE_API_BASE_URL ||
  '/api/v1';

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 30000,
});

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

export const executeNaturalLanguageQuery = async (
  prompt: string
): Promise<SQLQueryResponse> => {
  const response = await apiClient.post<SQLQueryResponse>('/ai/sql', {
    prompt,
  });

  return response.data;
};