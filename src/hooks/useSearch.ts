import { useState, useCallback } from 'react';
import { searchAPI, SearchResponse } from '../services/api';

export interface UseSearchReturn {
  search: (query: string) => Promise<void>;
  results: SearchResponse | null;
  isLoading: boolean;
  error: string | null;
  clearResults: () => void;
}

export const useSearch = (): UseSearchReturn => {
  const [results, setResults] = useState<SearchResponse | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const search = useCallback(async (query: string) => {
    if (!query.trim()) return;

    setIsLoading(true);
    setError(null);

    try {
      const searchResults = await searchAPI.search(query);
      setResults(searchResults);
    } catch (err: any) {
      console.error('Search error:', err);
      setError(err.response?.data?.detail || 'Search failed. Please try again.');
      setResults(null);
    } finally {
      setIsLoading(false);
    }
  }, []);

  const clearResults = useCallback(() => {
    setResults(null);
    setError(null);
  }, []);

  return {
    search,
    results,
    isLoading,
    error,
    clearResults
  };
};
