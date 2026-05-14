import React, { useEffect } from 'react';
import { Link } from 'react-router-dom';
import {
  FolderKanban,
  FileText,
  Users,
  Package,
  TrendingUp,
  TrendingDown,
  Clock,
  AlertCircle,
  ChevronRight,
  ArrowRight
} from 'lucide-react';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
  LineChart,
  Line,
} from 'recharts';
import { Layout } from '@/components/layout/Layout';
import { Card, Badge, StatCard } from '@/components/ui';
import { useDashboardStore } from '@/store/dashboardStore';
import { formatDate, formatStatus, getStatusColor, getPriorityColor, formatIncidentType, getIncidentTypeColor, timeAgo } from '@/utils/helpers';

const COLORS = ['#3B82F6', '#EF4444', '#F59E0B', '#22C55E', '#8B5CF6'];

export default function DashboardPage() {
  const {
    stats,
    recentCases,
    recentFIRs,
    crimeByType,
    caseStatusDistribution,
    monthlyTrends,
    isLoading,
    fetchDashboardData
  } = useDashboardStore();

  useEffect(() => {
    fetchDashboardData();
  }, []);

  if (isLoading) {
    return (
      <Layout>
        <div className="flex items-center justify-center min-h-[400px]">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
        </div>
      </Layout>
    );
  }

  return (
    <Layout>
      <div className="space-y-6">
        {/* Header */}
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold text-secondary-900">Dashboard</h1>
            <p className="text-secondary-500">Welcome back! Here's what's happening today.</p>
          </div>
          <div className="text-sm text-secondary-500">
            Last updated: {new Date().toLocaleTimeString()}
          </div>
        </div>

        {/* Stats Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          <StatCard
            label="Open Cases"
            value={stats?.open_cases || 0}
            icon={<FolderKanban className="w-6 h-6" />}
            trend={{ value: '+12%', isPositive: true }}
            color="blue"
          />
          <StatCard
            label="Pending FIRs"
            value={stats?.pending_firs || 0}
            icon={<FileText className="w-6 h-6" />}
            trend={{ value: '-5%', isPositive: false }}
            color="yellow"
          />
          <StatCard
            label="Under Investigation"
            value={stats?.under_investigation_cases || 0}
            icon={<Clock className="w-6 h-6" />}
            color="purple"
          />
          <StatCard
            label="Total Criminals"
            value={stats?.total_criminals || 0}
            icon={<Users className="w-6 h-6" />}
            trend={{ value: '+8%', isPositive: true }}
            color="red"
          />
        </div>

        {/* Charts Row */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Crime by Type */}
          <Card>
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-lg font-semibold">Crime by Type</h2>
              <Link to="/reports" className="text-sm text-primary-600 hover:text-primary-700 flex items-center gap-1">
                View All <ArrowRight size={16} />
              </Link>
            </div>
            <div className="h-72">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={crimeByType}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#E5E7EB" />
                  <XAxis
                    dataKey="case_type"
                    tick={{ fontSize: 12 }}
                    tickFormatter={(value) => formatIncidentType(value)}
                  />
                  <YAxis tick={{ fontSize: 12 }} />
                  <Tooltip formatter={(value) => [value, 'Cases']} />
                  <Bar dataKey="count" fill="#3B82F6" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </Card>

          {/* Case Status Distribution */}
          <Card>
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-lg font-semibold">Case Status</h2>
              <Link to="/cases" className="text-sm text-primary-600 hover:text-primary-700 flex items-center gap-1">
                View All <ArrowRight size={16} />
              </Link>
            </div>
            <div className="h-72 flex items-center">
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={caseStatusDistribution}
                    dataKey="count"
                    nameKey="status"
                    cx="50%"
                    cy="50%"
                    outerRadius={80}
                    label={({ status, percentage }) =>
                      `${formatStatus(status)} (${percentage}%)`
                    }
                    labelLine={false}
                  >
                    {caseStatusDistribution.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                    ))}
                  </Pie>
                  <Tooltip />
                </PieChart>
              </ResponsiveContainer>
            </div>
          </Card>
        </div>

        {/* Monthly Trends */}
        <Card>
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-semibold">Monthly Trends</h2>
          </div>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={monthlyTrends}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E5E7EB" />
                <XAxis dataKey="month" tick={{ fontSize: 12 }} />
                <YAxis tick={{ fontSize: 12 }} />
                <Tooltip />
                <Line
                  type="monotone"
                  dataKey="cases"
                  stroke="#3B82F6"
                  strokeWidth={2}
                  dot={{ fill: '#3B82F6' }}
                  name="Cases"
                />
                <Line
                  type="monotone"
                  dataKey="firs"
                  stroke="#F59E0B"
                  strokeWidth={2}
                  dot={{ fill: '#F59E0B' }}
                  name="FIRs"
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </Card>

        {/* Recent Activity */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Recent Cases */}
          <Card>
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-lg font-semibold">Recent Cases</h2>
              <Link to="/cases" className="text-sm text-primary-600 hover:text-primary-700 flex items-center gap-1">
                View All <ArrowRight size={16} />
              </Link>
            </div>
            <div className="space-y-3">
              {recentCases.length === 0 ? (
                <p className="text-center text-secondary-500 py-8">No recent cases</p>
              ) : (
                recentCases.map((caseItem) => (
                  <Link
                    key={caseItem.case_id}
                    to={`/cases/${caseItem.case_id}`}
                    className="flex items-center justify-between p-3 rounded-lg hover:bg-secondary-50 transition-colors"
                  >
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center gap-2">
                        <span className="font-medium text-secondary-900 truncate">
                          {caseItem.case_number}
                        </span>
                        <span className={`badge ${getPriorityColor(caseItem.case_priority)}`}>
                          {caseItem.case_priority}
                        </span>
                      </div>
                      <p className="text-sm text-secondary-500 truncate mt-1">
                        {caseItem.title}
                      </p>
                    </div>
                    <div className="flex items-center gap-2">
                      <span className={`badge ${getStatusColor(caseItem.case_status)}`}>
                        {formatStatus(caseItem.case_status)}
                      </span>
                      <ChevronRight size={16} className="text-secondary-400" />
                    </div>
                  </Link>
                ))
              )}
            </div>
          </Card>

          {/* Recent FIRs */}
          <Card>
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-lg font-semibold">Recent FIRs</h2>
              <Link to="/fir" className="text-sm text-primary-600 hover:text-primary-700 flex items-center gap-1">
                View All <ArrowRight size={16} />
              </Link>
            </div>
            <div className="space-y-3">
              {recentFIRs.length === 0 ? (
                <p className="text-center text-secondary-500 py-8">No recent FIRs</p>
              ) : (
                recentFIRs.map((fir) => (
                  <Link
                    key={fir.fir_id}
                    to={`/fir/${fir.fir_id}`}
                    className="flex items-center justify-between p-3 rounded-lg hover:bg-secondary-50 transition-colors"
                  >
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center gap-2">
                        <span className="font-medium text-secondary-900 truncate">
                          {fir.fir_number}
                        </span>
                        <span className={`badge ${getIncidentTypeColor(fir.incident_type)}`}>
                          {formatIncidentType(fir.incident_type)}
                        </span>
                      </div>
                      <p className="text-sm text-secondary-500 truncate mt-1">
                        {fir.incident_location}
                      </p>
                    </div>
                    <div className="flex items-center gap-2">
                      <span className={`badge ${getStatusColor(fir.status)}`}>
                        {formatStatus(fir.status)}
                      </span>
                      <ChevronRight size={16} className="text-secondary-400" />
                    </div>
                  </Link>
                ))
              )}
            </div>
          </Card>
        </div>
      </div>
    </Layout>
  );
}
