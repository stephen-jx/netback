// API Types

export interface Device {
  id: number;
  name: string;
  ip_address: string;
  vendor: VendorType;
  device_type: DeviceType;
  model?: string;
  serial_number?: string;
  protocol: Protocol;
  port: number;
  username: string;
  backup_enabled: boolean;
  backup_schedule?: string;
  group_id?: number;
  description?: string;
  location?: string;
  tags?: string;
  last_backup_at?: string;
  last_backup_status?: string;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export type VendorType = 'huawei' | 'h3c' | 'fortinet' | 'sangfor' | 'ruijie' | 'cisco' | 'juniper' | 'other';
export type DeviceType = 'switch' | 'router' | 'firewall' | 'load_balancer' | 'other';
export type Protocol = 'ssh' | 'telnet';

export interface DeviceCreate {
  name: string;
  ip_address: string;
  vendor: VendorType;
  device_type: DeviceType;
  model?: string;
  serial_number?: string;
  protocol?: Protocol;
  port?: number;
  username: string;
  password: string;
  enable_password?: string;
  backup_enabled?: boolean;
  backup_schedule?: string;
  group_id?: number;
  description?: string;
  location?: string;
  tags?: string;
}

export interface DeviceUpdate extends Partial<DeviceCreate> {
  is_active?: boolean;
}

export interface DeviceGroup {
  id: number;
  name: string;
  description?: string;
  device_count: number;
  created_at: string;
  updated_at: string;
}

export interface BackupRecord {
  id: number;
  device_id: number;
  device_name?: string;
  status: BackupStatus;
  file_path?: string;
  file_size?: number;
  checksum?: string;
  started_at: string;
  completed_at?: string;
  duration_seconds?: number;
  error_message?: string;
  has_changes?: boolean;
  trigger_type: string;
  triggered_by?: string;
}

export type BackupStatus = 'success' | 'failed' | 'running';

export interface PaginatedResponse<T> {
  total: number;
  items: T[];
}

export interface SystemStats {
  devices: {
    total: number;
    active: number;
    backup_enabled: number;
  };
  backups: {
    total: number;
    successful: number;
    failed: number;
  };
  groups: {
    total: number;
  };
}

export interface User {
  id: number;
  username: string;
  email?: string;
  is_active: boolean;
  is_superuser: boolean;
}

export interface LoginRequest {
  username: string;
  password: string;
}

export interface Token {
  access_token: string;
  token_type: string;
}