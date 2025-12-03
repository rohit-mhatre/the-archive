
import React, { useState, useEffect, useRef } from 'react';
import { createRoot } from 'react-dom/client';
import { ArrowRight, Search, FileText, Image, Hash, Clock, Plus, Upload, AlertCircle, CheckCircle, XCircle } from 'lucide-react';

// --- Hooks ---
import { useSearch } from './src/hooks/useSearch';
import { useUpload } from './src/hooks/useUpload';
import { useHealth } from './src/hooks/useHealth';

// --- Types ---
interface SearchResult {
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

const App = () => {
  const [query, setQuery] = useState('');
  const [viewState, setViewState] = useState<'initial' | 'searching' | 'results' | 'upload'>('initial');
  const inputRef = useRef<HTMLInputElement>(null);

  // Custom hooks
  const { search, results, isLoading, error, clearResults } = useSearch();
  const { upload, results: uploadResults, isUploading, error: uploadError, clearResults: clearUploadResults } = useUpload();
  const { health, isChecking: isCheckingHealth } = useHealth();

  const handleSearch = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!query.trim()) return;

    setViewState('searching');
    clearResults();

    try {
      await search(query);
      setViewState('results');
    } catch (err) {
      setViewState('initial');
    }
  };

  const handleReset = () => {
    setViewState('initial');
    setQuery('');
    clearResults();
    setTimeout(() => inputRef.current?.focus(), 100);
  };

  const handleUpload = () => {
    setViewState('upload');
  };

  const handleFileUpload = async (files: File[]) => {
    await upload(files);
    // Stay on upload view to show results
  };

  const handleBackToSearch = () => {
    setViewState('initial');
    clearUploadResults();
  };

  return (
    <div className="relative min-h-screen w-full flex flex-col z-10 p-6 md:p-12 lg:p-16 transition-all duration-700">
      
      {/* Header */}
      <header className="flex justify-between items-start mb-12 md:mb-24 opacity-0 animate-fade-up" style={{ animationDelay: '0.1s' }}>
        <div 
          className="cursor-pointer group"
          onClick={handleReset}
        >
          <h1 className="font-serif italic text-2xl md:text-3xl text-[#1A1A1A] group-hover:text-[#D94E35] transition-colors duration-300">
            The Archive.
          </h1>
          <p className="font-sans text-xs tracking-widest uppercase text-[#8C8C8C] mt-1 group-hover:text-[#1A1A1A] transition-colors">
            Semantic Index v2.0
          </p>
        </div>
        
        <nav className="hidden md:flex gap-8 font-sans text-sm text-[#595959] items-center">
          <button
            onClick={handleUpload}
            className="flex items-center gap-2 hover:text-[#D94E35] transition-colors"
          >
            <Upload size={16} />
            Upload
          </button>
          <a href="#" className="hover:text-[#D94E35] transition-colors">Index</a>
          <a href="#" className="hover:text-[#D94E35] transition-colors">Collections</a>
          <a href="#" className="hover:text-[#D94E35] transition-colors">About</a>

          {/* Health Status */}
          {health && (
            <div className="flex items-center gap-2 ml-4">
              <div className={`w-2 h-2 rounded-full ${health.all_healthy ? 'bg-green-500' : 'bg-red-500'}`}></div>
              <span className="text-xs text-[#8C8C8C]">
                {health.all_healthy ? 'All Systems' : 'Issues Detected'}
              </span>
            </div>
          )}
        </nav>
      </header>

      {/* Main Content */}
      <main className="flex-1 flex flex-col relative">
        
        {/* Search Section */}
        <div className={`transition-all duration-1000 ease-[cubic-bezier(0.22,1,0.36,1)] ${viewState === 'initial' ? 'translate-y-[20vh]' : 'translate-y-0'}`}>
          
          {viewState === 'initial' && (
            <div className="mb-8 overflow-hidden">
              <h2 className="font-serif text-5xl md:text-7xl lg:text-8xl text-[#1A1A1A] leading-[1.1] animate-fade-up" style={{ animationDelay: '0.2s' }}>
                What are you <br />
                <span className="italic text-[#595959]">looking for?</span>
              </h2>
            </div>
          )}

          <form onSubmit={handleSearch} className="w-full max-w-4xl relative group">
            <div className="relative flex items-center">
              <input
                ref={inputRef}
                type="text"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="Search the repository..."
                className={`w-full bg-transparent border-b transition-all duration-500 outline-none font-serif text-2xl md:text-4xl py-4 md:py-6 placeholder-[#B0B0B0] text-[#1A1A1A]
                  ${viewState === 'initial' ? 'border-[#1A1A1A]' : 'border-[#E5E5E5] focus:border-[#1A1A1A]'}`}
                autoFocus
              />
              
              <button 
                type="submit"
                disabled={viewState === 'searching' || !query.trim()}
                className={`absolute right-0 top-1/2 -translate-y-1/2 p-4 rounded-full transition-all duration-500 flex items-center justify-center overflow-hidden
                  ${query.trim() ? 'opacity-100 translate-x-0' : 'opacity-0 translate-x-4 pointer-events-none'}
                  ${viewState === 'searching' ? 'bg-[#F7F5F3]' : 'bg-[#1A1A1A] hover:bg-[#D94E35] text-white'}
                `}
              >
                {viewState === 'searching' ? (
                  <div className="w-5 h-5 border-2 border-[#1A1A1A] border-t-transparent rounded-full animate-spin" />
                ) : (
                  <ArrowRight size={24} />
                )}
              </button>
            </div>
            
            {viewState === 'initial' && (
               <div className="mt-4 flex gap-6 text-sm font-sans text-[#8C8C8C] animate-fade-up" style={{ animationDelay: '0.4s' }}>
                 <span>Try: "Neural Architectures"</span>
                 <span>or</span>
                 <span>"Symbolism in Data"</span>
               </div>
            )}
          </form>
        </div>

        {/* Results Section */}
        {viewState === 'results' && results && (
          <div className="mt-16 w-full max-w-4xl animate-fade-up">
            <div className="flex items-center justify-between mb-8 pb-4 border-b border-[#E5E5E5]">
              <div className="flex items-center gap-4">
                <span className="font-sans text-xs uppercase tracking-widest text-[#8C8C8C]">
                  {results.total_found} Results Found
                </span>
                {error && (
                  <div className="flex items-center gap-1 text-red-500 text-xs">
                    <AlertCircle size={12} />
                    {error}
                  </div>
                )}
              </div>
              <div className="flex gap-4">
                 <button className="p-2 hover:bg-[#E5E5E5] rounded transition-colors text-[#595959]"><Hash size={16}/></button>
                 <button className="p-2 hover:bg-[#E5E5E5] rounded transition-colors text-[#595959]"><Image size={16}/></button>
              </div>
            </div>

            {results.results.length > 0 ? (
              <div className="flex flex-col gap-0">
                {results.results.map((item, idx) => (
                  <div
                    key={item.document_id}
                    className="group relative py-8 md:py-10 border-b border-[#E5E5E5] hover:border-[#1A1A1A] transition-colors duration-300 cursor-pointer"
                    style={{ animation: 'fadeInUp 0.6s cubic-bezier(0.22, 1, 0.36, 1) forwards', animationDelay: `${idx * 0.1}s`, opacity: 0 }}
                  >
                    <div className="flex flex-col md:flex-row gap-4 md:gap-12 items-baseline">

                      {/* ID & Score */}
                      <div className="w-full md:w-48 flex-shrink-0 flex flex-row md:flex-col justify-between md:justify-start gap-2">
                        <span className="font-sans text-xs font-medium text-[#D94E35]">
                          #{item.document_id} — {item.file_type.toUpperCase()}
                        </span>
                        <span className="font-sans text-xs text-[#8C8C8C]">
                          {(item.score * 100).toFixed(1)}% match
                        </span>
                      </div>

                      {/* Content */}
                      <div className="flex-1">
                        <h3 className="font-serif text-2xl md:text-3xl text-[#1A1A1A] mb-3 group-hover:translate-x-2 transition-transform duration-300 ease-out">
                          {item.title}
                        </h3>

                        {/* Show relevant chunks */}
                        {item.relevant_chunks.slice(0, 2).map((chunk, chunkIdx) => (
                          <div key={chunkIdx} className="mb-3">
                            <p className="font-sans text-[#595959] leading-relaxed max-w-xl mb-2">
                              {chunk.text.length > 200 ? chunk.text.substring(0, 200) + '...' : chunk.text}
                            </p>
                            <span className="font-sans text-xs text-[#8C8C8C]">
                              Chunk {chunk.chunk_index} • {(chunk.score * 100).toFixed(1)}% relevance
                            </span>
                          </div>
                        ))}

                        <div className="flex items-center gap-6 font-sans text-xs text-[#8C8C8C]">
                          <span className="flex items-center gap-1">
                            <Clock size={12} />
                            {new Date(item.upload_date).toLocaleDateString()}
                          </span>
                          {item.relevant_chunks.length > 2 && (
                            <span>+{item.relevant_chunks.length - 2} more chunks</span>
                          )}
                        </div>
                      </div>

                      {/* Action Icon */}
                      <div className="opacity-0 group-hover:opacity-100 -translate-x-4 group-hover:translate-x-0 transition-all duration-300 text-[#1A1A1A]">
                         <Plus size={24} strokeWidth={1} />
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <div className="text-center py-12">
                <p className="text-xl text-[#8C8C8C] mb-4">No results found for "{results.query}"</p>
                <p className="text-sm text-[#8C8C8C]">Try different keywords or upload more documents</p>
              </div>
            )}

            {results.results.length > 0 && (
              <div className="mt-12 text-center">
                 <button className="font-sans text-sm uppercase tracking-widest text-[#1A1A1A] hover:text-[#D94E35] transition-colors border-b border-transparent hover:border-[#D94E35] pb-1">
                   Load More Results
                 </button>
              </div>
            )}
          </div>
        )}

        {/* Upload Section */}
        {viewState === 'upload' && (
          <div className="mt-16 w-full max-w-4xl animate-fade-up">
            <div className="mb-8">
              <button
                onClick={handleBackToSearch}
                className="font-sans text-sm uppercase tracking-widest text-[#1A1A1A] hover:text-[#D94E35] transition-colors border-b border-transparent hover:border-[#D94E35] pb-1 mb-8"
              >
                ← Back to Search
              </button>
              <h2 className="font-serif text-3xl md:text-4xl text-[#1A1A1A] mb-4">
                Upload Documents
              </h2>
              <p className="font-sans text-[#595959] max-w-xl">
                Upload PDF, DOCX, TXT files, or images. Documents will be processed for semantic search.
              </p>
            </div>

            <UploadModal
              onUpload={handleFileUpload}
              isUploading={isUploading}
              uploadResults={uploadResults}
              uploadError={uploadError}
            />

            {uploadResults.length > 0 && (
              <div className="mt-8 p-6 bg-[#F7F5F3] rounded-lg">
                <h3 className="font-serif text-xl mb-4 flex items-center gap-2">
                  <CheckCircle className="text-green-500" size={20} />
                  Upload Results
                </h3>
                <div className="space-y-2">
                  {uploadResults.map((result, idx) => (
                    <div key={idx} className="flex items-center justify-between p-3 bg-white rounded border">
                      <div>
                        <span className="font-sans font-medium">{result.filename}</span>
                        <span className="text-sm text-[#8C8C8C] ml-2">
                          ({(result.size / 1024).toFixed(1)} KB)
                        </span>
                      </div>
                      <span className="text-sm text-green-600">{result.status}</span>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}
      </main>

      {/* Footer */}
      <footer className="mt-24 pt-8 border-t border-[#E5E5E5] flex flex-col md:flex-row justify-between items-center text-xs font-sans text-[#8C8C8C] animate-fade-up" style={{ animationDelay: '0.5s' }}>
        <div className="flex gap-6 mb-4 md:mb-0 items-center">
          <span>AI Search Engine</span>
          <span>•</span>
          <div className="flex items-center gap-1">
            <div className={`w-2 h-2 rounded-full ${health?.services?.ollama ? 'bg-green-500' : 'bg-red-500'}`}></div>
            <span>Ollama</span>
          </div>
          <span>•</span>
          <div className="flex items-center gap-1">
            <div className={`w-2 h-2 rounded-full ${health?.services?.qdrant ? 'bg-green-500' : 'bg-red-500'}`}></div>
            <span>Qdrant</span>
          </div>
          <span>•</span>
          <div className="flex items-center gap-1">
            <div className={`w-2 h-2 rounded-full ${health?.services?.database ? 'bg-green-500' : 'bg-red-500'}`}></div>
            <span>Database</span>
          </div>
        </div>
        <div>
          &copy; 2024 AI Search Engine. All rights reserved.
        </div>
      </footer>
      
    </div>
  );
};

// --- Components ---
interface UploadModalProps {
  onUpload: (files: File[]) => void;
  isUploading: boolean;
  uploadResults: any[];
  uploadError: string | null;
}

const UploadModal: React.FC<UploadModalProps> = ({ onUpload, isUploading, uploadResults, uploadError }) => {
  const [files, setFiles] = useState<File[]>([]);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    const droppedFiles = Array.from(e.dataTransfer.files);
    setFiles(prev => [...prev, ...droppedFiles]);
  };

  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    const selectedFiles = Array.from(e.target.files || []);
    setFiles(prev => [...prev, ...selectedFiles]);
  };

  const removeFile = (index: number) => {
    setFiles(prev => prev.filter((_, i) => i !== index));
  };

  const handleUpload = () => {
    if (files.length > 0) {
      onUpload(files);
    }
  };

  const clearAll = () => {
    setFiles([]);
  };

  return (
    <div className="w-full">
      {/* Drop Zone */}
      <div
        onDrop={handleDrop}
        onDragOver={(e) => e.preventDefault()}
        onClick={() => fileInputRef.current?.click()}
        className="border-2 border-dashed border-[#E5E5E5] rounded-lg p-12 text-center hover:border-[#1A1A1A] transition-colors cursor-pointer group"
      >
        <Upload size={48} className="mx-auto mb-4 text-[#8C8C8C] group-hover:text-[#1A1A1A] transition-colors" />
        <p className="font-serif text-xl mb-2 text-[#1A1A1A]">Drop files here</p>
        <p className="font-sans text-sm text-[#8C8C8C] mb-4">or click to browse</p>
        <p className="font-sans text-xs text-[#8C8C8C]">
          Supports PDF, DOCX, TXT, PNG, JPG (max 50MB each)
        </p>
        <input
          ref={fileInputRef}
          type="file"
          multiple
          accept=".pdf,.docx,.txt,.png,.jpg,.jpeg"
          onChange={handleFileSelect}
          className="hidden"
        />
      </div>

      {/* File List */}
      {files.length > 0 && (
        <div className="mt-6">
          <div className="flex items-center justify-between mb-4">
            <span className="font-sans text-sm text-[#8C8C8C]">
              {files.length} file{files.length !== 1 ? 's' : ''} selected
            </span>
            <button
              onClick={clearAll}
              className="font-sans text-xs text-[#D94E35] hover:underline"
            >
              Clear all
            </button>
          </div>

          <div className="space-y-2 max-h-60 overflow-y-auto">
            {files.map((file, idx) => (
              <div key={idx} className="flex items-center justify-between p-3 bg-[#F7F5F3] rounded-lg">
                <div className="flex items-center gap-3">
                  <FileText size={16} className="text-[#8C8C8C]" />
                  <div>
                    <span className="font-sans text-sm font-medium text-[#1A1A1A]">{file.name}</span>
                    <span className="font-sans text-xs text-[#8C8C8C] ml-2">
                      {(file.size / 1024).toFixed(1)} KB
                    </span>
                  </div>
                </div>
                <button
                  onClick={() => removeFile(idx)}
                  className="text-[#8C8C8C] hover:text-[#D94E35] transition-colors"
                >
                  <XCircle size={16} />
                </button>
              </div>
            ))}
          </div>

          {/* Upload Button */}
          <button
            onClick={handleUpload}
            disabled={isUploading || files.length === 0}
            className="mt-6 w-full py-3 px-6 bg-[#1A1A1A] text-white font-sans text-sm uppercase tracking-widest rounded-lg hover:bg-[#D94E35] transition-colors disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
          >
            {isUploading ? (
              <>
                <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin" />
                Processing...
              </>
            ) : (
              <>
                <Upload size={16} />
                Upload {files.length} File{files.length !== 1 ? 's' : ''}
              </>
            )}
          </button>

          {uploadError && (
            <div className="mt-4 p-3 bg-red-50 border border-red-200 rounded-lg flex items-center gap-2">
              <AlertCircle size={16} className="text-red-500" />
              <span className="font-sans text-sm text-red-700">{uploadError}</span>
            </div>
          )}
        </div>
      )}
    </div>
  );
};

const root = createRoot(document.getElementById('root')!);
root.render(<App />);
