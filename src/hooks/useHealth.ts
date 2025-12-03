import { useState, useEffect, useCallback } from 'react';
import { searchAPI, HealthStatus } from '../services/api';

export interface UseHealthReturn {
  health: HealthStatus | null;
  isChecking: boolean;
  error: string | null;
  checkHealth: () => Promise<void>;
}

export const useHealth = (): UseHealthReturn => {
  const [health, setHealth] = useState<HealthStatus | null>(null);
  const [isChecking, setIsChecking] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const checkHealth = useCallback(async () => {
    setIsChecking(true);
    setError(null);

    try {
      const healthStatus = await searchAPI.health();
      setHealth(healthStatus);
    } catch (err: any) {
      console.error('Health check error:', err);
      setError('Unable to check service status');
      setHealth(null);
    } finally {
      setIsChecking(false);
    }
  }, []);

  // Auto-check health on mount
  useEffect(() => {
    checkHealth();
  }, [checkHealth]);

  return {
    health,
    isChecking,
    error,
    checkHealth
  };
};
