"use client";

import { useEffect, useState } from 'react';
import { Area, AreaChart as RechartsAreaChart, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';

interface AreaChartProps {
  data: { time: string; price: number }[];
  performanceMode?: string;
}

export default function AreaChart({ data, performanceMode = 'balanced' }: AreaChartProps) {
  // Determine color based on trend (latest vs previous)
  const getColor = () => {
    if (data.length < 2) return '#00FF41'; // Default to green
    
    const latest = data[data.length - 1]?.price;
    const previous = data[data.length - 2]?.price;
    
    if (!latest || !previous) return '#00FF41';
    
    const change = ((latest - previous) / previous) * 100;
    return change < -2 ? '#FF3366' : '#00FF41'; // Red if < -2%, Green otherwise
  };

  const strokeColor = getColor();

  return (
    <div className="w-full h-64">
      <ResponsiveContainer width="100%" height="100%">
        <RechartsAreaChart
          data={data}
          margin={{
            top: 10,
            right: 30,
            left: 0,
            bottom: 0,
          }}
        >
          <CartesianGrid strokeDasharray="3 3" stroke="#333" />
          <XAxis 
            dataKey="time" 
            tick={{ fill: '#aaa', fontSize: 12 }} 
            axisLine={{ stroke: '#444' }}
          />
          <YAxis 
            tick={{ fill: '#aaa', fontSize: 12 }} 
            axisLine={{ stroke: '#444' }}
          />
          <Tooltip 
            contentStyle={{ 
              backgroundColor: '#0f0f0f', 
              borderColor: '#222',
              color: '#fff'
            }} 
          />
          <Area 
            type="monotone" 
            dataKey="price" 
            stroke={strokeColor} 
            fill="url(#colorGradient)" 
            strokeWidth={2}
            isAnimationActive={performanceMode !== 'reliability'}
          />
          <defs>
            <linearGradient id="colorGradient" x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor={strokeColor} stopOpacity={0.8}/>
              <stop offset="95%" stopColor={strokeColor} stopOpacity={0.1}/>
            </linearGradient>
          </defs>
        </RechartsAreaChart>
      </ResponsiveContainer>
    </div>
  );
}