import { useState, useCallback } from 'react';
import { documentsAPI, UploadResponse } from '../services/api';

export interface UseUploadReturn {
  upload: (files: File[]) => Promise<void>;
  results: UploadResponse[];
  isUploading: boolean;
  error: string | null;
  clearResults: () => void;
}

export const useUpload = (): UseUploadReturn => {
  const [results, setResults] = useState<UploadResponse[]>([]);
  const [isUploading, setIsUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const upload = useCallback(async (files: File[]) => {
    if (files.length === 0) return;

    setIsUploading(true);
    setError(null);
    setResults([]);

    const uploadPromises = files.map(async (file) => {
      try {
        const result = await documentsAPI.upload(file);
        return { file, result, success: true };
      } catch (err: any) {
        console.error(`Upload error for ${file.name}:`, err);
        return {
          file,
          result: null,
          success: false,
          error: err.response?.data?.detail || 'Upload failed'
        };
      }
    });

    try {
      const uploadResults = await Promise.all(uploadPromises);
      const successfulUploads = uploadResults
        .filter(r => r.success)
        .map(r => r.result!);

      setResults(successfulUploads);

      // Show error if some uploads failed
      const failedCount = uploadResults.filter(r => !r.success).length;
      if (failedCount > 0) {
        setError(`${failedCount} file(s) failed to upload`);
      }
    } catch (err: any) {
      setError('Upload process failed');
    } finally {
      setIsUploading(false);
    }
  }, []);

  const clearResults = useCallback(() => {
    setResults([]);
    setError(null);
  }, []);

  return {
    upload,
    results,
    isUploading,
    error,
    clearResults
  };
};
