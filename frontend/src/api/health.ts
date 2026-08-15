/**
 * Health API Service
 * Handles application and database health diagnostics.
 */

import { apiClient } from './client';
import { HealthResponse, DatabaseHealthResponse } from '../types';

export const getHealth = async (): Promise<HealthResponse> => {
  const response = await apiClient.get<HealthResponse>('/api/health');
  return response.data;
};

export const getDatabaseHealth = async (): Promise<DatabaseHealthResponse> => {
  const response = await apiClient.get<DatabaseHealthResponse>('/api/health/db');
  return response.data;
};
