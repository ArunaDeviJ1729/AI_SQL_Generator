/**
 * Salary API Service
 * Handles salary queries, range filtering, and historical revisions.
 */

import { apiClient } from './client';
import {
  PaginatedResponse,
  SalaryListItem,
  SalaryQueryParams,
} from '../types';

export const getSalaries = async (
  params?: SalaryQueryParams
): Promise<PaginatedResponse<SalaryListItem>> => {
  const response = await apiClient.get<PaginatedResponse<SalaryListItem>>(
    '/api/salaries',
    { params }
  );
  return response.data;
};
