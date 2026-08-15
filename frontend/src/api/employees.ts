/**
 * Employee API Service
 * Handles employee list retrieval, pagination, filtering, search, and detail fetching.
 */

import { apiClient } from './client';
import {
  PaginatedResponse,
  EmployeeListItem,
  EmployeeDetail,
  EmployeeQueryParams,
} from '../types';

export const getEmployees = async (
  params?: EmployeeQueryParams
): Promise<PaginatedResponse<EmployeeListItem>> => {
  const response = await apiClient.get<PaginatedResponse<EmployeeListItem>>(
    '/api/employees',
    { params }
  );
  return response.data;
};

export const getEmployeeById = async (
  empId: number
): Promise<EmployeeDetail> => {
  const response = await apiClient.get<EmployeeDetail>(
    `/api/employees/${empId}`
  );
  return response.data;
};
