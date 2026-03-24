import React, { useEffect, useState } from 'react';
import {
  Card, Table, Button, Space, Tag, Modal, Form, Input, Select,
  message, Popconfirm, Typography, Tooltip
} from 'antd';
import {
  PlusOutlined, ReloadOutlined, DeleteOutlined, PlayCircleOutlined,
  ApiOutlined, EditOutlined
} from '@ant-design/icons';
import { devicesApi, groupsApi, systemApi } from '../services/api';
import type { Device, DeviceCreate, DeviceGroup, VendorType, DeviceType } from '../types';
import { useNavigate } from 'react-router-dom';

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

const Devices: React.FC = () => {
  const navigate = useNavigate();
  const [devices, setDevices] = useState<Device[]>([]);
  const [groups, setGroups] = useState<DeviceGroup[]>([]);
  const [loading, setLoading] = useState(true);
  const [modalVisible, setModalVisible] = useState(false);
  const [editingDevice, setEditingDevice] = useState<Device | null>(null);
  const [form] = Form.useForm();
  const [pagination, setPagination] = useState({ current: 1, pageSize: 20, total: 0 });
  const [searchText, setSearchText] = useState('');

  const fetchDevices = async (page = 1, search = '') => {
    setLoading(true);
    try {
      const data = await devicesApi.list({
        skip: (page - 1) * pagination.pageSize,
        limit: pagination.pageSize,
        search: search || undefined,
      });
      setDevices(data.items);
      setPagination(prev => ({ ...prev, current: page, total: data.total }));
    } catch (error) {
      message.error('获取设备列表失败');
    } finally {
      setLoading(false);
    }
  };

  const fetchGroups = async () => {
    try {
      const data = await groupsApi.list({ limit: 100 });
      setGroups(data.items);
    } catch (error) {
      console.error('Failed to fetch groups:', error);
    }
  };

  useEffect(() => {
    fetchDevices();
    fetchGroups();
  }, []);

  const handleCreate = () => {
    setEditingDevice(null);
    form.resetFields();
    form.setFieldsValue({ protocol: 'ssh', port: 22, backup_enabled: true });
    setModalVisible(true);
  };

  const handleEdit = (device: Device) => {
    setEditingDevice(device);
    form.setFieldsValue({
      ...device,
      password: '', // Don't show password
    });
    setModalVisible(true);
  };

  const handleSubmit = async () => {
    try {
      const values = await form.validateFields();
      if (editingDevice) {
        // Update
        const updateData = { ...values };
        if (!updateData.password) {
          delete updateData.password;
        }
        await devicesApi.update(editingDevice.id, updateData);
        message.success('设备更新成功');
      } else {
        // Create
        await devicesApi.create(values as DeviceCreate);
        message.success('设备创建成功');
      }
      setModalVisible(false);
      fetchDevices(pagination.current, searchText);
    } catch (error) {
      message.error(editingDevice ? '更新设备失败' : '创建设备失败');
    }
  };

  const handleDelete = async (id: number) => {
    try {
      await devicesApi.delete(id);
      message.success('设备删除成功');
      fetchDevices(pagination.current, searchText);
    } catch (error) {
      message.error('删除设备失败');
    }
  };

  const handleBackup = async (id: number) => {
    try {
      const result = await devicesApi.backup(id);
      if (result.status === 'success') {
        message.success('备份成功');
      } else {
        message.error(`备份失败: ${result.message}`);
      }
      fetchDevices(pagination.current, searchText);
    } catch (error) {
      message.error('备份失败');
    }
  };

  const handleTest = async (id: number) => {
    try {
      const result = await devicesApi.testConnection(id);
      if (result.success) {
        message.success('连接测试成功');
      } else {
        message.error(`连接测试失败: ${result.message}`);
      }
    } catch (error) {
      message.error('连接测试失败');
    }
  };

  const columns = [
    { title: 'ID', dataIndex: 'id', key: 'id', width: 60 },
    { title: '设备名称', dataIndex: 'name', key: 'name', render: (name: string, record: Device) => (
      <a onClick={() => navigate(`/devices/${record.id}`)}>{name}</a>
    )},
    { title: 'IP地址', dataIndex: 'ip_address', key: 'ip_address' },
    { 
      title: '厂商', 
      dataIndex: 'vendor', 
      key: 'vendor',
      render: (vendor: VendorType) => vendorNames[vendor] || vendor,
    },
    { 
      title: '类型', 
      dataIndex: 'device_type', 
      key: 'device_type',
      render: (type: DeviceType) => deviceTypeNames[type] || type,
    },
    { 
      title: '状态', 
      dataIndex: 'is_active', 
      key: 'is_active',
      render: (active: boolean) => (
        <Tag color={active ? 'green' : 'red'}>{active ? '活跃' : '停用'}</Tag>
      ),
    },
    {
      title: '最近备份',
      dataIndex: 'last_backup_at',
      key: 'last_backup_at',
      render: (time: string) => time ? new Date(time).toLocaleString('zh-CN') : '-',
    },
    {
      title: '备份状态',
      dataIndex: 'last_backup_status',
      key: 'last_backup_status',
      render: (status: string) => {
        if (!status) return '-';
        const color = status === 'success' ? 'green' : 'red';
        return <Tag color={color}>{status === 'success' ? '成功' : '失败'}</Tag>;
      },
    },
    {
      title: '操作',
      key: 'actions',
      width: 200,
      render: (_: unknown, record: Device) => (
        <Space size="small">
          <Tooltip title="备份">
            <Button size="small" icon={<PlayCircleOutlined />} onClick={() => handleBackup(record.id)} />
          </Tooltip>
          <Tooltip title="测试连接">
            <Button size="small" icon={<ApiOutlined />} onClick={() => handleTest(record.id)} />
          </Tooltip>
          <Tooltip title="编辑">
            <Button size="small" icon={<EditOutlined />} onClick={() => handleEdit(record)} />
          </Tooltip>
          <Popconfirm title="确定删除此设备？" onConfirm={() => handleDelete(record.id)}>
            <Button size="small" danger icon={<DeleteOutlined />} />
          </Popconfirm>
        </Space>
      ),
    },
  ];

  return (
    <div>
      <div style={{ marginBottom: 16, display: 'flex', justifyContent: 'space-between' }}>
        <Title level={4} style={{ margin: 0 }}>设备管理</Title>
        <Space>
          <Input.Search
            placeholder="搜索设备名称、IP..."
            onSearch={(value) => {
              setSearchText(value);
              fetchDevices(1, value);
            }}
            style={{ width: 250 }}
          />
          <Button type="primary" icon={<PlusOutlined />} onClick={handleCreate}>
            添加设备
          </Button>
          <Button icon={<ReloadOutlined />} onClick={() => fetchDevices(pagination.current, searchText)}>
            刷新
          </Button>
        </Space>
      </div>

      <Card>
        <Table
          columns={columns}
          dataSource={devices}
          rowKey="id"
          loading={loading}
          pagination={{
            ...pagination,
            showSizeChanger: true,
            showTotal: (total) => `共 ${total} 台设备`,
            onChange: (page) => fetchDevices(page, searchText),
          }}
        />
      </Card>

      <Modal
        title={editingDevice ? '编辑设备' : '添加设备'}
        open={modalVisible}
        onOk={handleSubmit}
        onCancel={() => setModalVisible(false)}
        width={600}
      >
        <Form form={form} layout="vertical">
          <Form.Item name="name" label="设备名称" rules={[{ required: true }]}>
            <Input placeholder="例如: 核心交换机-01" />
          </Form.Item>
          <Form.Item name="ip_address" label="IP地址" rules={[{ required: true }]}>
            <Input placeholder="例如: 192.168.1.1" />
          </Form.Item>
          <Form.Item name="vendor" label="厂商" rules={[{ required: true }]}>
            <Select placeholder="选择厂商">
              <Select.Option value="huawei">华为</Select.Option>
              <Select.Option value="h3c">华三</Select.Option>
              <Select.Option value="fortinet">飞塔</Select.Option>
              <Select.Option value="sangfor">深信服</Select.Option>
              <Select.Option value="ruijie">锐捷</Select.Option>
              <Select.Option value="cisco">Cisco</Select.Option>
              <Select.Option value="other">其他</Select.Option>
            </Select>
          </Form.Item>
          <Form.Item name="device_type" label="设备类型" rules={[{ required: true }]}>
            <Select placeholder="选择设备类型">
              <Select.Option value="switch">交换机</Select.Option>
              <Select.Option value="router">路由器</Select.Option>
              <Select.Option value="firewall">防火墙</Select.Option>
              <Select.Option value="load_balancer">负载均衡</Select.Option>
              <Select.Option value="other">其他</Select.Option>
            </Select>
          </Form.Item>
          <Form.Item name="username" label="用户名" rules={[{ required: true }]}>
            <Input placeholder="登录用户名" />
          </Form.Item>
          <Form.Item name="password" label="密码" rules={editingDevice ? [] : [{ required: true }]}>
            <Input.Password placeholder={editingDevice ? '留空保持原密码' : '登录密码'} />
          </Form.Item>
          <Form.Item name="protocol" label="连接协议">
            <Select>
              <Select.Option value="ssh">SSH</Select.Option>
              <Select.Option value="telnet">Telnet</Select.Option>
            </Select>
          </Form.Item>
          <Form.Item name="port" label="端口">
            <Input type="number" placeholder="22" />
          </Form.Item>
          <Form.Item name="group_id" label="所属分组">
            <Select placeholder="选择分组" allowClear>
              {groups.map(g => (
                <Select.Option key={g.id} value={g.id}>{g.name}</Select.Option>
              ))}
            </Select>
          </Form.Item>
          <Form.Item name="location" label="位置">
            <Input placeholder="例如: 北京机房-机柜A" />
          </Form.Item>
          <Form.Item name="description" label="描述">
            <Input.TextArea rows={2} placeholder="设备描述" />
          </Form.Item>
          <Form.Item name="backup_enabled" label="启用备份" valuePropName="checked">
            <Select>
              <Select.Option value={true}>是</Select.Option>
              <Select.Option value={false}>否</Select.Option>
            </Select>
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
};

export default Devices;