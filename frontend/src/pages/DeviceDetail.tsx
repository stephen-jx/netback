import React, { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import {
  Card, Descriptions, Button, Space, Tag, Table, Modal, message, Typography, Spin
} from 'antd';
import { ArrowLeftOutlined, PlayCircleOutlined, ApiOutlined } from '@ant-design/icons';
import { devicesApi } from '../services/api';
import type { Device, BackupRecord, VendorType, DeviceType } from '../types';

const { Title } = Typography;

const vendorNames: Record<VendorType, string> = {
  huawei: '华为',
  h3c: '华三',
  fortinet: '飞塔',
  sangfor: '深信服',
  ruijie: '锐捷',
  cisco: 'Cisco',
  juniper: 'Juniper',
  other: '其他',
};

const deviceTypeNames: Record<DeviceType, string> = {
  switch: '交换机',
  router: '路由器',
  firewall: '防火墙',
  load_balancer: '负载均衡',
  other: '其他',
};

const DeviceDetail: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [device, setDevice] = useState<Device | null>(null);
  const [backups, setBackups] = useState<BackupRecord[]>([]);
  const [configVisible, setConfigVisible] = useState(false);
  const [configContent, setConfigContent] = useState('');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (id) {
      fetchDevice();
      fetchBackups();
    }
  }, [id]);

  const fetchDevice = async () => {
    try {
      const data = await devicesApi.get(Number(id));
      setDevice(data);
    } catch (error) {
      message.error('获取设备信息失败');
    } finally {
      setLoading(false);
    }
  };

  const fetchBackups = async () => {
    try {
      const data = await devicesApi.getBackupHistory(Number(id), { limit: 20 });
      setBackups(data.items);
    } catch (error) {
      console.error('Failed to fetch backups:', error);
    }
  };

  const handleBackup = async () => {
    try {
      const result = await devicesApi.backup(Number(id));
      if (result.status === 'success') {
        message.success('备份成功');
        fetchBackups();
        fetchDevice();
      } else {
        message.error(`备份失败: ${result.message}`);
      }
    } catch (error) {
      message.error('备份失败');
    }
  };

  const handleTest = async () => {
    try {
      const result = await devicesApi.testConnection(Number(id));
      if (result.success) {
        message.success('连接测试成功');
      } else {
        message.error(`连接测试失败: ${result.message}`);
      }
    } catch (error) {
      message.error('连接测试失败');
    }
  };

  const handleViewConfig = async (backupId: number) => {
    try {
      const data = await devicesApi.getBackupHistory(Number(id));
      const backup = data.items.find(b => b.id === backupId);
      if (backup) {
        // For now, show backup info - config viewing would need another API call
        message.info('配置查看功能开发中');
      }
    } catch (error) {
      message.error('获取配置失败');
    }
  };

  const backupColumns = [
    { title: 'ID', dataIndex: 'id', key: 'id', width: 60 },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      render: (status: string) => (
        <Tag color={status === 'success' ? 'green' : status === 'failed' ? 'red' : 'blue'}>
          {status === 'success' ? '成功' : status === 'failed' ? '失败' : '运行中'}
        </Tag>
      ),
    },
    {
      title: '备份时间',
      dataIndex: 'started_at',
      key: 'started_at',
      render: (time: string) => new Date(time).toLocaleString('zh-CN'),
    },
    {
      title: '耗时',
      dataIndex: 'duration_seconds',
      key: 'duration_seconds',
      render: (seconds: number) => seconds ? `${seconds}秒` : '-',
    },
    {
      title: '文件大小',
      dataIndex: 'file_size',
      key: 'file_size',
      render: (size: number) => size ? `${(size / 1024).toFixed(2)} KB` : '-',
    },
    {
      title: '有变更',
      dataIndex: 'has_changes',
      key: 'has_changes',
      render: (changed: boolean) => changed === null ? '-' : changed ? '是' : '否',
    },
    {
      title: '触发方式',
      dataIndex: 'trigger_type',
      key: 'trigger_type',
      render: (type: string) => type === 'manual' ? '手动' : type === 'scheduled' ? '定时' : type,
    },
    {
      title: '操作',
      key: 'actions',
      render: (_: unknown, record: BackupRecord) => (
        <Button size="small" onClick={() => handleViewConfig(record.id)}>
          查看配置
        </Button>
      ),
    },
  ];

  if (loading) {
    return <Spin />;
  }

  if (!device) {
    return <div>设备不存在</div>;
  }

  return (
    <div>
      <div style={{ marginBottom: 16 }}>
        <Button icon={<ArrowLeftOutlined />} onClick={() => navigate('/devices')}>
          返回列表
        </Button>
      </div>

      <Card title="设备信息" style={{ marginBottom: 16 }}>
        <Space style={{ marginBottom: 16 }}>
          <Button type="primary" icon={<PlayCircleOutlined />} onClick={handleBackup}>
            立即备份
          </Button>
          <Button icon={<ApiOutlined />} onClick={handleTest}>
            测试连接
          </Button>
        </Space>

        <Descriptions bordered column={2}>
          <Descriptions.Item label="设备名称">{device.name}</Descriptions.Item>
          <Descriptions.Item label="IP地址">{device.ip_address}</Descriptions.Item>
          <Descriptions.Item label="厂商">{vendorNames[device.vendor] || device.vendor}</Descriptions.Item>
          <Descriptions.Item label="设备类型">{deviceTypeNames[device.device_type] || device.device_type}</Descriptions.Item>
          <Descriptions.Item label="型号">{device.model || '-'}</Descriptions.Item>
          <Descriptions.Item label="序列号">{device.serial_number || '-'}</Descriptions.Item>
          <Descriptions.Item label="连接协议">{device.protocol.toUpperCase()}</Descriptions.Item>
          <Descriptions.Item label="端口">{device.port}</Descriptions.Item>
          <Descriptions.Item label="用户名">{device.username}</Descriptions.Item>
          <Descriptions.Item label="状态">
            <Tag color={device.is_active ? 'green' : 'red'}>
              {device.is_active ? '活跃' : '停用'}
            </Tag>
          </Descriptions.Item>
          <Descriptions.Item label="备份启用">
            <Tag color={device.backup_enabled ? 'blue' : 'default'}>
              {device.backup_enabled ? '是' : '否'}
            </Tag>
          </Descriptions.Item>
          <Descriptions.Item label="备份计划">{device.backup_schedule || '默认'}</Descriptions.Item>
          <Descriptions.Item label="位置">{device.location || '-'}</Descriptions.Item>
          <Descriptions.Item label="最近备份">
            {device.last_backup_at ? new Date(device.last_backup_at).toLocaleString('zh-CN') : '-'}
          </Descriptions.Item>
          <Descriptions.Item label="最近备份状态">
            {device.last_backup_status ? (
              <Tag color={device.last_backup_status === 'success' ? 'green' : 'red'}>
                {device.last_backup_status === 'success' ? '成功' : '失败'}
              </Tag>
            ) : '-'}
          </Descriptions.Item>
          <Descriptions.Item label="描述">{device.description || '-'}</Descriptions.Item>
        </Descriptions>
      </Card>

      <Card title="备份历史">
        <Table
          columns={backupColumns}
          dataSource={backups}
          rowKey="id"
          pagination={{ pageSize: 10 }}
        />
      </Card>

      <Modal
        title="配置内容"
        open={configVisible}
        onCancel={() => setConfigVisible(false)}
        footer={null}
        width={800}
      >
        <pre style={{ maxHeight: 500, overflow: 'auto', background: '#f5f5f5', padding: 16 }}>
          {configContent}
        </pre>
      </Modal>
    </div>
  );
};

export default DeviceDetail;