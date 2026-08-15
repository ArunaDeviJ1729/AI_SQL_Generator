/**
 * Project Assignments API Service
 * Handles employee-to-project allocations, pagination, and relational filtering.
 */

import { apiClient } from './client';
import {
  PaginatedResponse,
  ProjectAssignmentResponse,
  ProjectAssignmentQueryParams,
} from '../types';

export const getProjectAssignments = async (
  params?: ProjectAssignmentQueryParams
): Promise<PaginatedResponse<ProjectAssignmentResponse>> => {
  const response = await apiClient.get<
    PaginatedResponse<ProjectAssignmentResponse>
  >('/api/project-assignments', { params });
  return response.data;
};
