import React, { useState, useEffect } from 'react';
import './index.css';
import OverallAnalysis from './components/OverallAnalysis';
import ContractorCards from './components/ContractorCards';

function App() {
  const [insightsData, setInsightsData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      setLoading(true);
      
      // Fetch insights data
      const insightsResponse = await fetch('http://localhost:8000/api/insights');

      if (!insightsResponse.ok) {
        throw new Error('Failed to fetch insights data');
      }
      
      const insights = await insightsResponse.json();
      setInsightsData(insights);
      
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-32 w-32 border-b-2 border-blue-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading insights...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="text-red-600 text-xl mb-4">Error: {error}</div>
          <button 
            onClick={fetchData}
            className="bg-blue-600 text-white px-4 py-2 rounded hover:bg-blue-700"
          >
            Retry
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <header className="bg-white shadow-sm border-b">
        <div className="container mx-auto px-4 py-6">
          <h1 className="text-3xl font-bold text-gray-900">Contractor Insights Dashboard</h1>
          <p className="text-gray-600 mt-2">Sales team analytics and contractor analysis</p>
        </div>
      </header>
      
      <main className="container mx-auto px-4 py-8">
        {insightsData && (
          <>
            <OverallAnalysis data={insightsData.overall_analysis} />
            <ContractorCards 
              contractors={insightsData.contractor_summaries}
            />
          </>
        )}
      </main>
    </div>
  );
}

export default App;
