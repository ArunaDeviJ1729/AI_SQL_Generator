/**
 * Projects API Service
 * Handles project listings, active status filtering, and team member roster views.
 */

import { apiClient } from './client';
import {
  PaginatedResponse,
  ProjectListItem,
  ProjectDetail,
  ProjectQueryParams,
} from '../types';

export const getProjects = async (
  params?: ProjectQueryParams
): Promise<PaginatedResponse<ProjectListItem>> => {
  const response = await apiClient.get<PaginatedResponse<ProjectListItem>>(
    '/api/projects',
    { params }
  );
  return response.data;
};

export const getProjectById = async (
  projectId: number
): Promise<ProjectDetail> => {
  const response = await apiClient.get<ProjectDetail>(
    `/api/projects/${projectId}`
  );
  return response.data;
};
