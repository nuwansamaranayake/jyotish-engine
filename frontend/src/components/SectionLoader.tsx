import React from 'react';

interface SectionLoaderProps {
  sectionName: string;
  message?: string;
}

export const SectionLoader: React.FC<SectionLoaderProps> = ({ 
  sectionName, 
  message = 'Loading...' 
}) => {
  return (
    <div className="flex flex-col items-center justify-center min-h-[200px] p-8">
      <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mb-4"></div>
      <h3 className="text-lg font-semibold text-gray-700 mb-2">{sectionName}</h3>
      <p className="text-gray-500 text-sm">{message}</p>
    </div>
  );
};

export default SectionLoader;
