import React from 'react';
import { Layout } from '@/components/layout/Layout';
import { Card } from '@/components/ui';
import { Users, Shield, Building, Settings, Plus } from 'lucide-react';

export default function AdminPage() {
  return (
    <Layout>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold text-secondary-900">Administration</h1>
            <p className="text-secondary-500">Manage users, roles, and system settings</p>
          </div>
          <button className="btn btn-primary">
            <Plus size={20} />
            <span className="ml-2">Add User</span>
          </button>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <Card className="hover:shadow-md transition-shadow cursor-pointer">
            <div className="flex items-center gap-4">
              <div className="p-3 rounded-lg bg-blue-100 text-blue-600">
                <Users size={24} />
              </div>
              <div>
                <h3 className="font-semibold">User Management</h3>
                <p className="text-sm text-secondary-500">Manage system users</p>
              </div>
            </div>
          </Card>

          <Card className="hover:shadow-md transition-shadow cursor-pointer">
            <div className="flex items-center gap-4">
              <div className="p-3 rounded-lg bg-green-100 text-green-600">
                <Shield size={24} />
              </div>
              <div>
                <h3 className="font-semibold">Role Management</h3>
                <p className="text-sm text-secondary-500">Define roles and permissions</p>
              </div>
            </div>
          </Card>

          <Card className="hover:shadow-md transition-shadow cursor-pointer">
            <div className="flex items-center gap-4">
              <div className="p-3 rounded-lg bg-purple-100 text-purple-600">
                <Building size={24} />
              </div>
              <div>
                <h3 className="font-semibold">Departments</h3>
                <p className="text-sm text-secondary-500">Manage departments</p>
              </div>
            </div>
          </Card>
        </div>

        <Card>
          <h2 className="text-lg font-semibold mb-4">System Settings</h2>
          <div className="space-y-4">
            <div className="flex items-center justify-between p-4 bg-secondary-50 rounded-lg">
              <div>
                <h3 className="font-medium">Email Notifications</h3>
                <p className="text-sm text-secondary-500">Enable email notifications for case updates</p>
              </div>
              <label className="relative inline-flex items-center cursor-pointer">
                <input type="checkbox" className="sr-only peer" defaultChecked />
                <div className="w-11 h-6 bg-secondary-200 peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-primary-300 rounded-full peer peer-checked:after:translate-x-full rtl:peer-checked:after:-translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:start-[2px] after:bg-white after:border-secondary-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-primary-600"></div>
              </label>
            </div>
            <div className="flex items-center justify-between p-4 bg-secondary-50 rounded-lg">
              <div>
                <h3 className="font-medium">Audit Logging</h3>
                <p className="text-sm text-secondary-500">Track all system activities</p>
              </div>
              <label className="relative inline-flex items-center cursor-pointer">
                <input type="checkbox" className="sr-only peer" defaultChecked />
                <div className="w-11 h-6 bg-secondary-200 peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-primary-300 rounded-full peer peer-checked:after:translate-x-full rtl:peer-checked:after:-translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:start-[2px] after:bg-white after:border-secondary-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-primary-600"></div>
              </label>
            </div>
          </div>
        </Card>
      </div>
    </Layout>
  );
}
