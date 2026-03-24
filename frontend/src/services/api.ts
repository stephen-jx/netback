import axios from 'axios';
import type { 
  Device, DeviceCreate, DeviceUpdate,
  DeviceGroup,
  BackupRecord,
  PaginatedResponse,
  SystemStats,
  LoginRequest, Token, User
} from '../types';

const api = axios.create({
  baseURL: '/api/v1',
  timeout: 30000,
});

// Add auth token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Handle auth errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// Auth API
export const authApi = {
  login: async (data: LoginRequest): Promise<Token> => {
    const response = await api.post('/auth/login', data);
    return response.data;
  },
  register: async (data: LoginRequest & { email?: string }): Promise<User> => {
    const response = await api.post('/auth/register', data);
    return response.data;
  },
  getCurrentUser: async (): Promise<User> => {
    const response = await api.get('/auth/me');
    return response.data;
  },
};

// Devices API
export const devicesApi = {
  list: async (params?: {
    skip?: number;
    limit?: number;
    vendor?: string;
    device_type?: string;
    group_id?: number;
    is_active?: boolean;
    search?: string;
  }): Promise<PaginatedResponse<Device>> => {
    const response = await api.get('/devices', { params });
    return response.data;
  },
  get: async (id: number): Promise<Device> => {
    const response = await api.get(`/devices/${id}`);
    return response.data;
  },
  create: async (data: DeviceCreate): Promise<Device> => {
    const response = await api.post('/devices', data);
    return response.data;
  },
  update: async (id: number, data: DeviceUpdate): Promise<Device> => {
    const response = await api.put(`/devices/${id}`, data);
    return response.data;
  },
  delete: async (id: number): Promise<void> => {
    await api.delete(`/devices/${id}`);
  },
  backup: async (id: number): Promise<{ status: string; backup_id: number; message: string }> => {
    const response = await api.post(`/devices/${id}/backup`);
    return response.data;
  },
  testConnection: async (id: number): Promise<{ success: boolean; message: string }> => {
    const response = await api.post(`/devices/${id}/test`);
    return response.data;
  },
  getBackupHistory: async (id: number, params?: { skip?: number; limit?: number }): Promise<PaginatedResponse<BackupRecord>> => {
    const response = await api.get(`/devices/${id}/backups`, { params });
    return response.data;
  },
};

// Groups API
export const groupsApi = {
  list: async (params?: { skip?: number; limit?: number }): Promise<PaginatedResponse<DeviceGroup>> => {
    const response = await api.get('/groups', { params });
    return response.data;
  },
  get: async (id: number): Promise<DeviceGroup> => {
    const response = await api.get(`/groups/${id}`);
    return response.data;
  },
  create: async (data: { name: string; description?: string }): Promise<DeviceGroup> => {
    const response = await api.post('/groups', data);
    return response.data;
  },
  update: async (id: number, data: { name?: string; description?: string }): Promise<DeviceGroup> => {
    const response = await api.put(`/groups/${id}`, data);
    return response.data;
  },
  delete: async (id: number): Promise<void> => {
    await api.delete(`/groups/${id}`);
  },
};

// Backups API
export const backupsApi = {
  list: async (params?: {
    skip?: number;
    limit?: number;
    device_id?: number;
    status?: string;
  }): Promise<PaginatedResponse<BackupRecord>> => {
    const response = await api.get('/backups', { params });
    return response.data;
  },
  get: async (id: number): Promise<BackupRecord> => {
    const response = await api.get(`/backups/${id}`);
    return response.data;
  },
  getConfig: async (id: number): Promise<{ config: string; checksum: string; file_size: number }> => {
    const response = await api.get(`/backups/${id}/config`);
    return response.data;
  },
  trigger: async (deviceIds: number[]): Promise<{ total: number; success: number; failed: number; backup_ids: number[] }> => {
    const response = await api.post('/backups/trigger', { device_ids: deviceIds, trigger_type: 'manual' });
    return response.data;
  },
  compare: async (backupId1: number, backupId2: number): Promise<{
    device_id: number;
    device_name: string;
    diff: string;
    has_changes: boolean;
  }> => {
    const response = await api.get(`/backups/compare/${backupId1}/${backupId2}`);
    return response.data;
  },
};

// System API
export const systemApi = {
  getStats: async (): Promise<SystemStats> => {
    const response = await api.get('/stats');
    return response.data;
  },
  getVendors: async (): Promise<{ vendors: string[]; vendor_details: Record<string, { name: string; types: string[]; protocols: string[] }> }> => {
    const response = await api.get('/vendors');
    return response.data;
  },
  getScheduledJobs: async (): Promise<{ jobs: unknown[]; running: boolean }> => {
    const response = await api.get('/scheduler/jobs');
    return response.data;
  },
};

export default api;