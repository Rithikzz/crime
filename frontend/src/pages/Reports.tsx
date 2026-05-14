import React from 'react';
import { Layout } from '@/components/layout/Layout';
import { Card } from '@/components/ui';
import { BarChart3, Download, FileText, Calendar } from 'lucide-react';

const reportTypes = [
  {
    title: 'Crime Statistics Summary',
    description: 'Overview of all crime types and their frequencies',
    icon: BarChart3,
    color: 'bg-blue-100 text-blue-600'
  },
  {
    title: 'Case Clearance Rate',
    description: 'Analysis of case resolution and closure rates',
    icon: FileText,
    color: 'bg-green-100 text-green-600'
  },
  {
    title: 'FIR Status Report',
    description: 'First Information Reports by status',
    icon: FileText,
    color: 'bg-purple-100 text-purple-600'
  },
  {
    title: 'Monthly Crime Trends',
    description: 'Month-over-month crime analysis',
    icon: Calendar,
    color: 'bg-yellow-100 text-yellow-600'
  },
  {
    title: 'Department Performance',
    description: 'Department-wise case handling metrics',
    icon: BarChart3,
    color: 'bg-red-100 text-red-600'
  },
  {
    title: 'Evidence Status Report',
    description: 'Evidence items by status and type',
    icon: FileText,
    color: 'bg-indigo-100 text-indigo-600'
  }
];

export default function ReportsPage() {
  return (
    <Layout>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold text-secondary-900">Reports</h1>
            <p className="text-secondary-500">Generate and view system reports</p>
          </div>
          <button className="btn btn-secondary">
            <Download size={20} />
            <span className="ml-2">Export All</span>
          </button>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {reportTypes.map((report, index) => (
            <Card key={index} className="hover:shadow-md transition-shadow cursor-pointer">
              <div className="flex items-start gap-4">
                <div className={`p-3 rounded-lg ${report.color}`}>
                  <report.icon className="w-6 h-6" />
                </div>
                <div className="flex-1">
                  <h3 className="font-semibold text-secondary-900">{report.title}</h3>
                  <p className="text-sm text-secondary-500 mt-1">{report.description}</p>
                </div>
              </div>
              <div className="mt-4 pt-4 border-t border-secondary-100 flex gap-2">
                <button className="text-sm text-primary-600 hover:text-primary-700 font-medium">
                  View Report
                </button>
                <span className="text-secondary-300">|</span>
                <button className="text-sm text-secondary-500 hover:text-secondary-700">
                  Download PDF
                </button>
              </div>
            </Card>
          ))}
        </div>

        <Card>
          <h2 className="text-lg font-semibold mb-4">Custom Report Builder</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
            <div>
              <label className="label">Report Type</label>
              <select className="input">
                <option value="">Select type...</option>
                <option value="crime_stats">Crime Statistics</option>
                <option value="case_analysis">Case Analysis</option>
                <option value="fir_report">FIR Report</option>
              </select>
            </div>
            <div>
              <label className="label">Date From</label>
              <input type="date" className="input" />
            </div>
            <div>
              <label className="label">Date To</label>
              <input type="date" className="input" />
            </div>
            <div>
              <label className="label">Format</label>
              <select className="input">
                <option value="pdf">PDF</option>
                <option value="excel">Excel</option>
                <option value="csv">CSV</option>
              </select>
            </div>
          </div>
          <div className="mt-4 flex gap-2">
            <button className="btn btn-secondary">Preview</button>
            <button className="btn btn-primary">Generate Report</button>
          </div>
        </Card>
      </div>
    </Layout>
  );
}
