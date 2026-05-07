import { useState, useCallback } from 'react';
import { apiService } from '../services/api';
import { VerifyResponse } from '../types';

export function useVerifyMedicine() {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<VerifyResponse | null>(null);

  const verify = useCallback(async (identifier: string) => {
    if (!identifier.trim()) return null;

    setLoading(true);
    setError(null);
    setResult(null);

    try {
      const response = await apiService.verifyMedicine({ identifier: identifier.trim() });
      setResult(response);
      return response;
    } catch (err: any) {
      const message = err.message || 'An unexpected error occurred';
      setError(message);
      return { status: 'error', message } as VerifyResponse;
    } finally {
      setLoading(false);
    }
  }, []);

  const reset = useCallback(() => {
    setResult(null);
    setError(null);
    setLoading(false);
  }, []);

  return { verify, loading, error, result, reset };
}
