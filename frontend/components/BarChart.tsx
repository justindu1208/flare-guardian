import React from 'react';

interface BarChartProps {
  data: number[];
  maxValue?: number;
  color?: string;
  className?: string;
}

const BarChart: React.FC<BarChartProps> = ({ 
  data, 
  maxValue = 100, 
  color = 'bg-primary', 
  className = '' 
}) => {
  return (
    <div className={`flex items-end h-16 w-full p-2 ${className}`}>
      {data.map((value, index) => {
        const heightPercentage = Math.min(100, (value / maxValue) * 100);
        return (
          <div
            key={index}
            className={`${color} mx-0.5 rounded-t transition-all duration-300 ease-in-out`}
            style={{
              height: `${heightPercentage}%`,
              width: `${100 / data.length}%`,
              minHeight: '2px'
            }}
          />
        );
      })}
    </div>
  );
};

export default BarChart;