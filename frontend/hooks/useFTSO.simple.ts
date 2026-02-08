"use client";

import { useState, useEffect } from 'react';

// Simplified FTSO hook without external API calls to avoid CORS issues
export function useFTSO() {
  const [assets, setAssets] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Generate realistic mock data that simulates real API responses
  const generateMockData = () => {
    const now = Date.now();
    const baseBTC = 43250 + Math.sin(now / 10000) * 500; // Oscillating around $43,250
    const baseETH = 2650 + Math.sin(now / 8000) * 100;   // Oscillating around $2,650
    const baseXRP = 0.52 + Math.sin(now / 12000) * 0.05; // Oscillating around $0.52

    return [
      {
        symbol: 'BTC',
        price: parseFloat(baseBTC.toFixed(2)),
        value: 28000,
        change24h: parseFloat((Math.random() * 4 - 2).toFixed(2)), // -2% to +2%
        sparklineData: Array.from({length: 24}, (_, i) => 
          parseFloat((baseBTC + Math.sin(i/3) * 200 + Math.random() * 50).toFixed(2))
        )
      },
      {
        symbol: 'ETH', 
        price: parseFloat(baseETH.toFixed(2)),
        value: 12000,
        change24h: parseFloat((Math.random() * 3 - 1.5).toFixed(2)), // -1.5% to +1.5%
        sparklineData: Array.from({length: 24}, (_, i) => 
          parseFloat((baseETH + Math.sin(i/2.5) * 80 + Math.random() * 30).toFixed(2))
        )
      },
      {
        symbol: 'XRP',
        price: parseFloat(baseXRP.toFixed(4)),
        value: 5900,
        change24h: parseFloat((Math.random() * 6 - 3).toFixed(2)), // -3% to +3%
        sparklineData: Array.from({length: 24}, (_, i) => 
          parseFloat((baseXRP + Math.sin(i/4) * 0.02 + Math.random() * 0.01).toFixed(4))
        )
      }
    ];
  };

  useEffect(() => {
    const fetchData = () => {
      try {
        console.log('[FTSO] Generating mock data...');
        const mockData = generateMockData();
        setAssets(mockData);
        setLoading(false);
        setError(null);
        console.log('[FTSO] Mock data generated:', mockData);
      } catch (err: any) {
        console.error('[FTSO] Data generation error:', err);
        setError(err.message);
        setLoading(false);
      }
    };

    // Initial load
    fetchData();

    // Refresh every 30 seconds to simulate live data
    const interval = setInterval(fetchData, 30000);

    return () => clearInterval(interval);
  }, []);

  return { assets, loading, error };
}