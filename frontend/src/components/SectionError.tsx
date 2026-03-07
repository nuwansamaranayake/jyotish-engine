import React from 'react';
import { AlertTriangle } from 'lucide-react';

interface SectionErrorProps {
  sectionName: string;
  error: string;
  onRetry?: () => void;
}

export const SectionError: React.FC<SectionErrorProps> = ({ 
  sectionName, 
  error,
  onRetry 
}) => {
  return (
    <div className="flex flex-col items-center justify-center min-h-[200px] p-8 bg-red-50 border border-red-200 rounded-lg">
      <AlertTriangle className="w-12 h-12 text-red-600 mb-4" />
      <h3 className="text-lg font-semibold text-red-800 mb-2">{sectionName} Error</h3>
      <p className="text-red-600 text-sm text-center mb-4">{error}</p>
      {onRetry && (
        <button
          onClick={onRetry}
          className="px-4 py-2 bg-red-600 text-white rounded hover:bg-red-700 transition-colors"
        >
          Retry
        </button>
      )}
    </div>
  );
};

export default SectionError;
