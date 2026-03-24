import React, { useEffect, useState } from 'react';
import { Card, Table, Tag, Button, Space, Typography, message } from 'antd';
import { ReloadOutlined } from '@ant-design/icons';
import { backupsApi } from '../services/api';
import type { BackupRecord } from '../types';
import { useNavigate } from 'react-router-dom';

const { Title } = Typography;

const Backups: React.FC = () => {
  const navigate = useNavigate();
  const [backups, setBackups] = useState<BackupRecord[]>([]);
  const [loading, setLoading] = useState(true);
  const [pagination, setPagination] = useState({ current: 1, pageSize: 20, total: 0 });

  const fetchBackups = async (page = 1) => {
    setLoading(true);
    try {
      const data = await backupsApi.list({
        skip: (page - 1) * pagination.pageSize,
        limit: pagination.pageSize,
      });
      setBackups(data.items);
      setPagination(prev => ({ ...prev, current: page, total: data.total }));
    } catch (error) {
      message.error('获取备份记录失败');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchBackups();
  }, []);

  const columns = [
    { title: 'ID', dataIndex: 'id', key: 'id', width: 60 },
    {
      title: '设备',
      dataIndex: 'device_name',
      key: 'device_name',
      render: (name: string, record: BackupRecord) => (
        <a onClick={() => navigate(`/devices/${record.device_id}`)}>{name || `设备 ${record.device_id}`}</a>
      ),
    },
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
      title: '开始时间',
      dataIndex: 'started_at',
      key: 'started_at',
      render: (time: string) => new Date(time).toLocaleString('zh-CN'),
    },
    {
      title: '完成时间',
      dataIndex: 'completed_at',
      key: 'completed_at',
      render: (time: string) => time ? new Date(time).toLocaleString('zh-CN') : '-',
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
      render: (changed: boolean) => changed === null ? '-' : (
        <Tag color={changed ? 'orange' : 'default'}>{changed ? '是' : '否'}</Tag>
      ),
    },
    {
      title: '触发方式',
      dataIndex: 'trigger_type',
      key: 'trigger_type',
      render: (type: string) => type === 'manual' ? '手动' : type === 'scheduled' ? '定时' : type,
    },
    {
      title: '错误信息',
      dataIndex: 'error_message',
      key: 'error_message',
      ellipsis: true,
      render: (msg: string) => msg || '-',
    },
  ];

  return (
    <div>
      <div style={{ marginBottom: 16, display: 'flex', justifyContent: 'space-between' }}>
        <Title level={4} style={{ margin: 0 }}>备份记录</Title>
        <Button icon={<ReloadOutlined />} onClick={() => fetchBackups(pagination.current)}>
          刷新
        </Button>
      </div>

      <Card>
        <Table
          columns={columns}
          dataSource={backups}
          rowKey="id"
          loading={loading}
          pagination={{
            ...pagination,
            showSizeChanger: true,
            showTotal: (total) => `共 ${total} 条记录`,
            onChange: (page) => fetchBackups(page),
          }}
        />
      </Card>
    </div>
  );
};

export default Backups;