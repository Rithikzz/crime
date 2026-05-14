import { clsx, type ClassValue } from 'clsx';
import { twMerge } from 'tailwind-merge';

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function formatDate(date: string | Date): string {
  return new Date(date).toLocaleDateString('en-US', {
    year: 'numeric',
    month: 'short',
    day: 'numeric'
  });
}

export function formatDateTime(date: string | Date): string {
  return new Date(date).toLocaleString('en-US', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  });
}

export function formatTime(date: string | Date): string {
  return new Date(date).toLocaleTimeString('en-US', {
    hour: '2-digit',
    minute: '2-digit'
  });
}

export function formatStatus(status: string): string {
  return status
    .split('_')
    .map(word => word.charAt(0).toUpperCase() + word.slice(1))
    .join(' ');
}

export function formatIncidentType(type: string): string {
  const types: Record<string, string> = {
    theft: 'Theft',
    assault: 'Assault',
    robbery: 'Robbery',
    burglary: 'Burglary',
    fraud: 'Fraud',
    cybercrime: 'Cybercrime',
    homicide: 'Homicide',
    kidnapping: 'Kidnapping',
    vandalism: 'Vandalism',
    drug_offense: 'Drug Offense',
    sexual_offense: 'Sexual Offense',
    other: 'Other'
  };
  return types[type] || type;
}

export function getStatusColor(status: string): string {
  const colors: Record<string, string> = {
    open: 'badge-info',
    pending: 'badge-warning',
    verified: 'badge-success',
    assigned: 'badge-info',
    under_investigation: 'badge-warning',
    awaiting_trial: 'bg-purple-100 text-purple-800',
    closed: 'badge-success',
    archived: 'badge-gray'
  };
  return colors[status] || 'badge-gray';
}

export function getPriorityColor(priority: string): string {
  const colors: Record<string, string> = {
    low: 'badge-gray',
    medium: 'badge-warning',
    high: 'badge-danger',
    critical: 'bg-purple-100 text-purple-800'
  };
  return colors[priority] || 'badge-gray';
}

export function getIncidentTypeColor(type: string): string {
  const colors: Record<string, string> = {
    theft: 'bg-yellow-100 text-yellow-800',
    assault: 'bg-red-100 text-red-800',
    robbery: 'bg-orange-100 text-orange-800',
    burglary: 'bg-purple-100 text-purple-800',
    fraud: 'bg-blue-100 text-blue-800',
    cybercrime: 'bg-indigo-100 text-indigo-800',
    homicide: 'bg-red-100 text-red-800',
    kidnapping: 'bg-gray-100 text-gray-800',
    vandalism: 'bg-pink-100 text-pink-800',
    drug_offense: 'bg-green-100 text-green-800',
    sexual_offense: 'bg-red-100 text-red-800',
    other: 'bg-secondary-100 text-secondary-800'
  };
  return colors[type] || 'bg-secondary-100 text-secondary-800';
}

export function timeAgo(date: string | Date): string {
  const now = new Date();
  const past = new Date(date);
  const diffMs = now.getTime() - past.getTime();
  
  const minutes = Math.floor(diffMs / 60000);
  const hours = Math.floor(minutes / 60);
  const days = Math.floor(hours / 24);
  
  if (days > 0) return `${days}d ago`;
  if (hours > 0) return `${hours}h ago`;
  if (minutes > 0) return `${minutes}m ago`;
  return 'Just now';
}
