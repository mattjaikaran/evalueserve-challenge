'use client';

import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { useConnectionStatus } from '@/hooks/use-health-check';
import { AlertCircle, CheckCircle, Wifi, WifiOff } from 'lucide-react';
import { memo } from 'react';

function ConnectionStatusComponent() {
  const { isOnline, isChecking, lastCheck, error, refetch } =
    useConnectionStatus();

  const getStatusIcon = () => {
    if (isChecking) {
      return <Wifi className="h-3 w-3 animate-pulse" />;
    }
    if (isOnline) {
      return <CheckCircle className="h-3 w-3" />;
    }
    return <WifiOff className="h-3 w-3" />;
  };

  const getStatusColor = () => {
    if (isChecking) return 'bg-yellow-100 text-yellow-800 border-yellow-200';
    if (isOnline) return 'bg-green-100 text-green-800 border-green-200';
    return 'bg-red-100 text-red-800 border-red-200';
  };

  const getStatusText = () => {
    if (isChecking) return 'Checking...';
    if (isOnline) return 'Connected';
    return 'Offline';
  };

  return (
    <div className="flex items-center space-x-2">
      <Badge className={`text-xs ${getStatusColor()}`}>
        {getStatusIcon()}
        <span className="ml-1">{getStatusText()}</span>
      </Badge>

      {error && (
        <Button
          variant="ghost"
          size="sm"
          onClick={() => refetch()}
          className="text-xs text-red-600 hover:text-red-700 p-1 h-auto"
          title="Retry connection"
        >
          <AlertCircle className="h-3 w-3" />
        </Button>
      )}

      {lastCheck && (
        <span className="text-xs text-gray-500">
          Last check: {new Date(lastCheck).toLocaleTimeString()}
        </span>
      )}
    </div>
  );
}

export const ConnectionStatus = memo(ConnectionStatusComponent);
