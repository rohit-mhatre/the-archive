import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1';

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000, // 30 seconds
});

// Request interceptor for auth headers if needed
api.interceptors.request.use(
  (config) => {
    // Add auth headers here if needed
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => {
    return response;
  },
  (error) => {
    console.error('API Error:', error);
    return Promise.reject(error);
  }
);

export interface SearchResult {
  document_id: number;
  title: string;
  score: number;
  file_type: string;
  upload_date: string;
  relevant_chunks: Array<{
    text: string;
    score: number;
    chunk_index: number;
  }>;
}

export interface SearchResponse {
  query: string;
  results: SearchResult[];
  total_found: number;
  message?: string;
}

export interface UploadResponse {
  id: number;
  filename: string;
  size: number;
  status: string;
  message: string;
}

export interface DocumentInfo {
  id: number;
  title: string;
  filename: string;
  file_type: string;
  file_size: number;
  upload_date: string;
  chunk_count: number;
}

export interface HealthStatus {
  services: {
    ollama: boolean;
    qdrant: boolean;
    database: boolean;
  };
  all_healthy: boolean;
}

export const searchAPI = {
  // Semantic search
  search: async (query: string, limit: number = 10): Promise<SearchResponse> => {
    const response = await api.get('/search', { params: { query, limit } });
    return response.data;
  },

  // Check service health
  health: async (): Promise<HealthStatus> => {
    const response = await api.get('/health/services');
    return response.data;
  }
};

export const documentsAPI = {
  // Upload document
  upload: async (file: File): Promise<UploadResponse> => {
    const formData = new FormData();
    formData.append('file', file);

    const response = await api.post('/documents/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },

  // List documents
  list: async (skip: number = 0, limit: number = 50): Promise<DocumentInfo[]> => {
    const response = await api.get('/documents', { params: { skip, limit } });
    return response.data;
  },

  // Get document details
  get: async (id: number): Promise<any> => {
    const response = await api.get(`/documents/${id}`);
    return response.data;
  },

  // Delete document
  delete: async (id: number): Promise<any> => {
    const response = await api.delete(`/documents/${id}`);
    return response.data;
  }
};

export default api;
