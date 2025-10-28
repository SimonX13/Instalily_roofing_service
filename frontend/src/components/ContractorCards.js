import React from 'react';

const ContractorCards = ({ contractors }) => {
  if (!contractors || contractors.length === 0) {
    return (
      <div className="text-center py-8">
        <p className="text-gray-500">No contractor data available</p>
      </div>
    );
  }

  const getRatingColor = (rating) => {
    if (rating >= 0.8) return 'text-green-600 bg-green-100';
    if (rating >= 0.8) return 'text-yellow-600 bg-yellow-100';
    return 'text-red-600 bg-red-100';
  };

  const getRatingComparisonColor = (comparison) => {
    if (comparison?.includes('above')) return 'text-green-600';
    if (comparison?.includes('below')) return 'text-red-600';
    return 'text-gray-600';
  };


  return (
    <div>
      <h2 className="text-2xl font-bold text-gray-900 mb-6">Contractor Analysis</h2>
      
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {contractors.map((contractor, index) => (
          <div key={index} className="bg-white rounded-lg shadow-md hover:shadow-lg transition-shadow duration-200">
            <div className="p-6">
              {/* Header */}
              <div className="flex items-start justify-between mb-4">
                <div className="flex-1">
                  <h3 className="text-lg font-semibold text-gray-900 mb-1">
                    {contractor.contractor_name || 'Unknown Contractor'}
                  </h3>
                  <p className="text-sm text-gray-600">{contractor.location || 'Location not available'}</p>
                </div>
                <div className={`px-3 py-1 rounded-full text-sm font-medium ${getRatingColor(contractor.rating)}`}>
                  {contractor.rating ? contractor.rating.toFixed(1) : 'N/A'}
                </div>
              </div>

              {/* Rating Info */}
              <div className="mb-4">
                <div className="flex items-center justify-between text-sm">
                  <span className="text-gray-600">Rating Count:</span>
                  <span className="font-medium">{contractor.rating_count || 0}</span>
                </div>
                <div className="flex items-center justify-between text-sm mt-1">
                  <span className="text-gray-600">vs Average:</span>
                  <span className={`font-medium ${getRatingComparisonColor(contractor.rating_comparison)}`}>
                    {contractor.rating_comparison || 'N/A'}
                  </span>
                </div>
                {contractor.funding_year && contractor.funding_year !== 'unknown' && (
                  <div className="flex items-center justify-between text-sm mt-1">
                    <span className="text-gray-600">Founded:</span>
                    <span className="font-medium">{contractor.funding_year}</span>
                  </div>
                )}
              </div>

              {/* Key Insights - The Gem */}
              <div className="border-t pt-4">
                <h4 className="text-sm font-semibold text-gray-700 mb-2 flex items-center">
                  <svg className="w-4 h-4 text-yellow-500 mr-2" fill="currentColor" viewBox="0 0 20 20">
                    <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" />
                  </svg>
                  Key Insights
                </h4>
                <p className="text-sm text-gray-700 leading-relaxed">
                  {contractor.key_insights || 'No insights available for this contractor.'}
                </p>
              </div>


              {/* Action Buttons */}
              <div className="mt-4 pt-4 border-t">
                <div className="flex space-x-2">
                  <button className="flex-1 bg-blue-600 text-white text-sm py-2 px-3 rounded hover:bg-blue-700 transition-colors">
                    View Details
                  </button>
                  <button className="flex-1 bg-gray-100 text-gray-700 text-sm py-2 px-3 rounded hover:bg-gray-200 transition-colors">
                    Contact
                  </button>
                </div>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default ContractorCards;
