"use client";

import { useState, useEffect, useMemo, useRef } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { useAssetMonitorData } from "../hooks/useFTSO";
import {
  AreaChart,
  Area,
  BarChart,
  Bar,
  Cell,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  LineChart,
  Line,
  PieChart,
  Pie
} from "recharts";
import AIChatBox from "./AIChatBox";
import MerkleVisualizer from "./MerkleVisualizer";

// 添加自定义CSS样式
const customStyles = `
  .pulse-once { animation: pulseAnimation 0.5s ease-in-out; }
  @keyframes pulseAnimation {
    0% { box-shadow: 0 0 0 0 rgba(255, 0, 0, 0.7); }
    70% { box-shadow: 0 0 0 10px rgba(255, 0, 0, 0); }
    100% { box-shadow: 0 0 0 0 rgba(255, 0, 0, 0); }
  }
  .security-breathing-light { transition: all 0.3s ease; }
  
  /* 金融级专业度样式 */
  .glassmorphism-card {
    background: rgba(30, 30, 30, 0.8);
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 0.5rem;
    box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.3), 0 10px 10px -5px rgba(0, 0, 0, 0.1);
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
  }
  
  .breathing-light {
    animation: breathing 2s ease-in-out infinite;
  }
  
  @keyframes breathing {
    0%, 100% { opacity: 0.6; transform: scale(1); }
    50% { opacity: 1; transform: scale(1.05); }
  }
  
  .sparkline-hover {
    transition: all 0.2s ease;
  }
  
  .sparkline-hover:hover {
    transform: scaleY(1.2);
    filter: brightness(1.2);
  }
  
  .node-glow {
    filter: drop-shadow(0 0 8px rgba(0, 255, 255, 0.7));
    animation: nodePulse 1.5s ease-in-out infinite alternate;
  }
  
  @keyframes nodePulse {
    from { opacity: 0.7; }
    to { opacity: 1; }
  }
  
  @keyframes node-pulse {
    0% { transform: scale(1); filter: drop-shadow(0 0 8px rgba(16,185,129,0.8)); }
    50% { transform: scale(1.2); filter: drop-shadow(0 0 16px rgba(16,185,129,1)); }
    100% { transform: scale(1); filter: drop-shadow(0 0 8px rgba(16,185,129,0.8)); }
  }
  .node-pulse {
    animation: node-pulse 1s ease-in-out;
  }
  
  @keyframes float {
    0% { transform: translateY(0px) translateX(0px); opacity: 0.3; }
    25% { transform: translateY(-10px) translateX(5px); opacity: 0.7; }
    50% { transform: translateY(-20px) translateX(-5px); opacity: 0.9; }
    75% { transform: translateY(-10px) translateX(5px); opacity: 0.7; }
    100% { transform: translateY(0px) translateX(0px); opacity: 0.3; }
  }
  
  /* 隐藏滚动条 */
  .hide-scrollbar::-webkit-scrollbar {
    display: none;
  }
  .hide-scrollbar {
    -ms-overflow-style: none;
    scrollbar-width: none;
  }
  .scanline-overlay {
    background-image: repeating-linear-gradient(
      0deg,
      rgba(0, 255, 255, 0.05) 0px,
      rgba(0, 255, 255, 0.05) 1px,
      transparent 1px,
      transparent 3px
    );
  }
  .swarm-chain-line { stroke-dasharray: 4, 4; animation: dash 1s linear infinite; }
  @keyframes dash { to { stroke-dashoffset: -8; } }
  
  .prediction-endpoint {
    animation: breathing 2s ease-in-out infinite;
  }
  
  @keyframes breathing {
    0%, 100% { opacity: 0.8; transform: scale(1); }
    50% { opacity: 1; transform: scale(1.3); }
  }
  
  /* Enhanced radar pulse effect */
  @keyframes radar-pulse {
    0% { transform: scale(0.8); opacity: 0.7; }
    50% { transform: scale(1.2); opacity: 1; }
    100% { transform: scale(1.5); opacity: 0; }
  }
  
  /* Sparse chart styles for Asset Monitor */
  .sparse-bar-chart .recharts-bar-rectangle {
    shape-rendering: crispEdges;
  }
  .sparse-bar-chart .recharts-bar-rectangles {
    stroke-width: 0.8px;
  }
`;

// High-frequency data generation for Asset Monitor
const generateHighDensityData = (basePrice: number, change24h: number, symbol: string) => {
  const dataPoints = 40; // 30-50 bars as requested
  const data = [];
  let currentPrice = basePrice * (1 - change24h / 200); // Start from adjusted base
  
  // Use deterministic seed based on symbol
  const seed = symbol.charCodeAt(0) + (symbol.charCodeAt(symbol.length - 1) || 0);
  
  for (let i = 0; i < dataPoints; i++) {
    // Deterministic pseudo-random using sine wave
    const randomValue = Math.sin(seed * 12.9898 + i * 78.233) * 43758.5453;
    const fluctuation = (randomValue - Math.floor(randomValue)) * 0.3 - 0.15; // ±15%波动
    const trend = change24h > 0 ? 0.002 : -0.002; // Gentle trending
    
    currentPrice = currentPrice * (1 + fluctuation + trend);
    
    // Deterministic opacity
    const opacityValue = Math.sin(seed * 45.123 + i * 23.456) * 0.15 + 0.85;
    
    data.push({
      index: i,
      value: Math.max(currentPrice, basePrice * 0.95), // Prevent extreme drops
      opacity: opacityValue
    });
  }
  
  return data;
};

// External API only - no mock data

const mockLogs = [
  { id: 1, timestamp: "14:32:15", level: "INFO", message: "FTSO price update received" },
  { id: 2, timestamp: "14:31:42", level: "WARN", message: "Network latency detected" },
  { id: 3, timestamp: "14:30:55", level: "INFO", message: "TEE attestation verified" },
  { id: 4, timestamp: "14:30:12", level: "INFO", message: "[MCP] Context fetched from Google_Finance_Connector via MCP protocol" },
  { id: 5, timestamp: "14:29:48", level: "INFO", message: "[GUARDRAIL] Semantic analysis passed: trade execution approved" },
  { id: 6, timestamp: "14:29:20", level: "WARN", message: "[SWARM] Agent S→A communication verified through Guardrail-Shield" },
];

const mockAgents = [
  { id: "s", name: "[S] Sentry", status: "active", lastSeen: "2s ago" },
  { id: "A", name: "[A] Analyst", status: "active", lastSeen: "5s ago" },
  { id: "G", name: "[G] Guardrail", status: "active", lastSeen: "3s ago" },
  { id: "E", name: "[E] Executor", status: "standby", lastSeen: "12s ago" },
];

const mockEvidenceFeed = [
  { id: 1, txid: "0xb4c...f2a9", type: "BTC", confidence: 95, timestamp: "14:32:15" },
  { id: 2, txid: "0xa1d...8c3f", type: "ETH", confidence: 87, timestamp: "14:32:12" },
];

// Generate high-density pitch data for Analyst Prediction - Full Width Professional Terminal
const generatePitchData = (basePrice: number, change24h: number): any[] => {
  const totalPoints = 100;  // Exactly 100 points for full-width coverage
  const data = [];
  
  // Historical data points (0-50): Realistic past 1 hour波动
  const historicalVolatility = Math.abs(change24h) * 0.02; // 2% of 24h change for hourly scale
  const baseHistoricalPrice = basePrice / (1 + change24h / 100);
  
  for (let i = 0; i < 51; i++) {  // Points 0-50 (51 points)
    const timeProgress = i / 50; // 0 to 1
    
    // Trend component: slight drift toward current price
    const trend = change24h * 0.3 * timeProgress * 0.01;
    
    // Volatility component: realistic market noise
    const noise = (Math.random() - 0.5) * historicalVolatility * baseHistoricalPrice;
    
    // Cyclic component: short-term market cycles
    const cycle1 = Math.sin(timeProgress * Math.PI * 3) * historicalVolatility * baseHistoricalPrice * 0.3;
    const cycle2 = Math.sin(timeProgress * Math.PI * 7) * historicalVolatility * baseHistoricalPrice * 0.1;
    
    const price = baseHistoricalPrice * (1 + trend) + noise + cycle1 + cycle2;
    
    data.push({
      time: Math.round(timeProgress * 100), // 0-100 scale
      price: Math.max(price, basePrice * 0.95), // Floor at 95% of base
      type: 'historical',
      opacity: 0.7 + (timeProgress * 0.3) // Fade in opacity
    });
  }
  
  // Prediction data points (51-100): Future 30-minute forecast
  const lastHistoricalPrice = data[50].price;
  const predictionConfidence = 0.85; // 85% confidence
  const predictionVolatility = historicalVolatility * 0.7; // Less volatile predictions
  
  for (let i = 51; i < 100; i++) {  // Points 51-99 (49 points)
    const forecastProgress = (i - 50) / 49; // 0 to 1
    
    // Prediction trend: based on 24h change direction
    const predictionTrend = change24h * 0.005 * forecastProgress; // Subtle continuation
    
    // Sine wave component for technical pattern
    const sineWave = Math.sin(forecastProgress * Math.PI * 2) * predictionVolatility * lastHistoricalPrice * 0.5;
    
    // Random perturbation with decreasing amplitude
    const perturbation = (Math.random() - 0.5) * predictionVolatility * lastHistoricalPrice * (1 - forecastProgress * 0.7);
    
    // Confidence decay: predictions become less certain over time
    const confidenceFactor = 1 - (forecastProgress * 0.3); // Max 30% uncertainty increase
    
    const price = (lastHistoricalPrice * (1 + predictionTrend) + sineWave + perturbation) * confidenceFactor;
    
    data.push({
      time: Math.round(50 + forecastProgress * 50), // 50-100 scale
      price: Math.max(price, lastHistoricalPrice * 0.97), // Floor at 97% of last price
      type: 'forecast',
      opacity: 1 - (forecastProgress * 0.4) // Decreasing opacity
    });
  }
  
  // Final prediction point (Point 100): The TARGET
  const finalTrend = change24h * 0.008; // Stronger final move
  const finalPrice = lastHistoricalPrice * (1 + finalTrend) + 
                    (Math.random() - 0.5) * predictionVolatility * lastHistoricalPrice * 0.3;
  
  data.push({
    time: 100,
    price: Math.max(finalPrice, lastHistoricalPrice * 0.98),
    type: 'forecast',
    opacity: 0.8
  });
  
  return data;
};

// Legacy initial data removed - using dynamic component instead

// Truth Matrix 4x4 Grid Cell Types
interface TruthMatrixCell {
  id: string;
  label: string;
  status: 'verified' | 'warning' | 'error' | 'pending' | 'scanning';
  value: boolean;
  data: {
    price?: number;
    source?: string;
    status: string;
    timestamp?: string;
    [key: string]: any;
  };
  miniChart?: number[];
  hexCode?: string;
}

interface TruthMatrixGridProps {
  matrixState: TruthMatrixCell[][];
  isScanning: boolean;
  scanRow: number;
  scanCol: number;
  isEmergency: boolean;
  tradeStep: number;
  crashStep: number;
  onCellClick: (cell: TruthMatrixCell, row: number, col: number) => void;
}

// Generate deterministic hex code for micro-monitor (SSR-safe)
const generateHexCode = (seed: number = 0) => {
  const chars = '0123456789ABCDEF';
  let hex = '0x';
  // Use deterministic pseudo-random based on seed
  let x = Math.sin(seed) * 10000;
  for (let i = 0; i < 8; i++) {
    x = Math.sin(x + i) * 10000;
    hex += chars[Math.floor((x - Math.floor(x)) * 16)];
  }
  return hex;
};

// Generate mini chart data (SSR-safe with seed)
const generateMiniChart = (trend: 'up' | 'down' | 'neutral', seed: number = 0) => {
  const data = [];
  let base = 50;
  for (let i = 0; i < 10; i++) {
    // Deterministic pseudo-random
    const x = Math.sin(seed + i) * 10000;
    const rand = x - Math.floor(x);
    const change = trend === 'up' ? rand * 10 : trend === 'down' ? -rand * 10 : (rand - 0.5) * 10;
    base += change;
    data.push(Math.max(10, Math.min(90, base)));
  }
  return data;
};

// Row-based color themes
const rowColors = {
  0: { primary: '#38BDF8', secondary: '#0EA5E9', glow: 'rgba(56,189,248,0.5)', name: 'Ice Blue' },      // Data Layer - Ice Blue
  1: { primary: '#A855F7', secondary: '#7C3AED', glow: 'rgba(168,85,247,0.5)', name: 'Deep Purple' },    // AI Layer - Deep Purple
  2: { primary: '#F59E0B', secondary: '#D97706', glow: 'rgba(245,158,11,0.5)', name: 'Amber' },          // Safety Layer - Amber
  3: { primary: '#10B981', secondary: '#059669', glow: 'rgba(16,185,129,0.5)', name: 'Emerald' },        // Consensus Layer - Emerald
};

// Truth Matrix 4x4 Grid Cell Component
const TruthMatrixCell = ({ 
  cell, 
  row, 
  col, 
  isScanning, 
  isCurrentScan,
  isEmergency,
  tradeStep,
  crashStep,
  onClick 
}: { 
  cell: TruthMatrixCell; 
  row: number; 
  col: number; 
  isScanning: boolean;
  isCurrentScan: boolean;
  isEmergency: boolean;
  tradeStep: number;
  crashStep: number;
  onClick: () => void;
}) => {
  const colors = rowColors[row as keyof typeof rowColors];
  
  // Emergency state for Row 3 (Safety) and Row 4 (Consensus)
  const isEmergencyRow = isEmergency && (row === 2 || row === 3);
  
  // Trade execution animation states
  const isTradeFlashing = tradeStep === 0 && (row === 0 || row === 1); // T-3s: Row 1 & 2 flash
  const isTradeSafety = tradeStep === 1 && row === 2; // T-2s: Row 3 enforces
  const isTradeConsensus = tradeStep === 2 && row === 3; // T-1s: Row 4 all green
  const isTradeExecuting = tradeStep === 3 && row === 3 && col === 3; // T-0: EXEC lights up
  
  // Crash mode animation states
  const isCrashAIDetect = crashStep === 1 && row === 1 && (col === 0 || col === 2); // TREND, CONF flash red
  const isCrashSafety = crashStep === 2 && row === 2 && col === 1; // THRESH flashes
  const isCrashConsensus = crashStep >= 3 && row === 3; // Row 4
  const isCrashHITL = crashStep === 4 && row === 3 && col === 3; // EXEC yellow pending
  
  const getStatusColor = () => {
    if (isCrashHITL) return 'border-[#F59E0B] shadow-[0_0_30px_rgba(245,158,11,0.8)] animate-pulse';
    if (isCrashAIDetect) return 'border-[#EF4444] shadow-[0_0_25px_rgba(239,68,68,0.8)] animate-pulse';
    if (isCrashSafety) return 'border-[#EF4444] shadow-[0_0_25px_rgba(239,68,68,0.8)] animate-pulse';
    if (isCrashConsensus && crashStep < 4) return 'border-[#F59E0B] shadow-[0_0_20px_rgba(245,158,11,0.6)]';
    if (isTradeExecuting) return 'border-[#00FF9D] shadow-[0_0_30px_rgba(0,255,157,0.8)] animate-pulse';
    if (isTradeConsensus) return 'border-[#00FF9D] shadow-[0_0_20px_rgba(0,255,157,0.6)]';
    if (isTradeSafety) return 'border-[#F59E0B] shadow-[0_0_20px_rgba(245,158,11,0.6)] animate-pulse';
    if (isTradeFlashing) return `border-[${colors.primary}] shadow-[0_0_25px_${colors.glow}] animate-pulse`;
    if (isEmergencyRow) return 'border-[#EF4444] shadow-[0_0_20px_rgba(239,68,68,0.6)] animate-pulse';
    if (isCurrentScan) return `border-[${colors.primary}] shadow-[0_0_20px_${colors.glow}]`;
    switch (cell.status) {
      case 'verified': return `border-[${colors.primary}] shadow-[0_0_15px_${colors.glow}]`;
      case 'warning': return 'border-[#F59E0B] shadow-[0_0_15px_rgba(245,158,11,0.4)]';
      case 'error': return 'border-[#EF4444] shadow-[0_0_15px_rgba(239,68,68,0.4)]';
      case 'pending': return 'border-gray-600';
      default: return `border-[${colors.primary}]/30`;
    }
  };

  const getStatusBg = () => {
    if (isCrashHITL) return 'bg-[#F59E0B]/30';
    if (isCrashAIDetect) return 'bg-[#EF4444]/25';
    if (isCrashSafety) return 'bg-[#EF4444]/25';
    if (isCrashConsensus && crashStep < 4) return 'bg-[#F59E0B]/20';
    if (isTradeExecuting) return 'bg-[#00FF9D]/30';
    if (isTradeConsensus) return 'bg-[#00FF9D]/20';
    if (isTradeSafety) return 'bg-[#F59E0B]/20';
    if (isTradeFlashing) return `bg-[${colors.primary}]/25`;
    if (isEmergencyRow) return 'bg-[#EF4444]/20';
    if (isCurrentScan) return `bg-[${colors.primary}]/20`;
    switch (cell.status) {
      case 'verified': return `bg-[${colors.primary}]/10`;
      case 'warning': return 'bg-[#F59E0B]/10';
      case 'error': return 'bg-[#EF4444]/10';
      case 'pending': return 'bg-gray-800/50';
      default: return 'bg-black/40';
    }
  };

  const getStatusTextColor = () => {
    switch (cell.status) {
      case 'verified': return `text-[${colors.primary}]`;
      case 'warning': return 'text-[#F59E0B]';
      case 'error': return 'text-[#EF4444]';
      default: return `text-[${colors.primary}]`;
    }
  };

  // Canvas pulse animation ref
  const canvasRef = useRef<HTMLCanvasElement>(null);
  
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    
    const ctx = canvas.getContext('2d');
    if (!ctx) return;
    
    let animationId: number;
    let phase = 0;
    
    const animate = () => {
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      
      // Draw subtle pulse rings
      const centerX = canvas.width / 2;
      const centerY = canvas.height / 2;
      
      for (let i = 0; i < 3; i++) {
        const radius = (phase + i * 15) % 40;
        const alpha = 1 - (radius / 40);
        
        ctx.beginPath();
        ctx.arc(centerX, centerY, radius, 0, Math.PI * 2);
        ctx.strokeStyle = `${colors.primary}${Math.floor(alpha * 30).toString(16).padStart(2, '0')}`;
        ctx.lineWidth = 1;
        ctx.stroke();
      }
      
      phase += 0.5;
      animationId = requestAnimationFrame(animate);
    };
    
    animate();
    
    return () => cancelAnimationFrame(animationId);
  }, [colors.primary]);

  return (
    <motion.div
      className={`relative rounded-lg border-2 ${getStatusColor()} ${getStatusBg()} backdrop-blur-sm p-2 cursor-pointer overflow-hidden transition-all duration-300`}
      style={{ borderColor: isCurrentScan ? colors.primary : undefined }}
      whileHover={{ scale: 1.08, borderColor: colors.primary, boxShadow: `0 0 25px ${colors.glow}` }}
      whileTap={{ scale: 0.95 }}
      onClick={onClick}
      initial={{ opacity: 0, scale: 0.8 }}
      animate={{ opacity: 1, scale: 1 }}
      transition={{ duration: 0.3, delay: (row * 4 + col) * 0.05 }}
    >
      {/* Canvas Pulse Animation Background */}
      <canvas
        ref={canvasRef}
        width={80}
        height={60}
        className="absolute inset-0 w-full h-full pointer-events-none opacity-50"
      />
      
      {/* Scanning overlay */}
      {isCurrentScan && (
        <motion.div
          className="absolute inset-0 bg-gradient-to-r from-transparent via-white/20 to-transparent"
          animate={{ x: ['-100%', '100%'] }}
          transition={{ duration: 0.6, repeat: Infinity }}
        />
      )}
      
      {/* Cell Header */}
      <div className="flex justify-between items-center mb-1 relative z-10">
        <span className="text-[8px] font-bold font-mono uppercase tracking-wider" style={{ color: isCrashSafety ? '#EF4444' : colors.primary }}>
          {cell.label}
        </span>
        <div 
          className="w-2 h-2 rounded-full animate-pulse"
          style={{ 
            backgroundColor: cell.status === 'verified' ? colors.primary : cell.status === 'error' ? '#EF4444' : '#6B7280',
            boxShadow: cell.status === 'verified' ? `0 0 8px ${colors.glow}` : undefined
          }}
        />
      </div>
      
      {/* Crash Mode: Stop-loss Triggered Label */}
      {isCrashSafety && (
        <motion.div 
          className="absolute top-5 left-1 right-1 text-[7px] font-mono text-[#EF4444] text-center z-20 bg-black/60 rounded px-1"
          initial={{ opacity: 0, y: -5 }}
          animate={{ opacity: 1, y: 0 }}
        >
          STOP-LOSS TRIGGERED
        </motion.div>
      )}
      
      {/* Micro Monitor - Mini Chart */}
      <div className="h-8 mb-1 relative z-10">
        <ResponsiveContainer width="100%" height="100%">
          <AreaChart data={cell.miniChart?.map((v, i) => ({ i, v })) || []}>
            <defs>
              <linearGradient id={`gradient-${cell.id}-${row}`} x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stopColor={colors.primary} stopOpacity={0.4} />
                <stop offset="100%" stopColor={colors.secondary} stopOpacity={0} />
              </linearGradient>
            </defs>
            <Area
              type="monotone"
              dataKey="v"
              stroke={colors.primary}
              strokeWidth={1.5}
              fill={`url(#gradient-${cell.id}-${row})`}
              isAnimationActive={false}
            />
          </AreaChart>
        </ResponsiveContainer>
      </div>
      
      {/* Hex Code / Status */}
      <div className="text-[9px] font-mono truncate relative z-10" style={{ color: colors.primary }}>
        {cell.hexCode}
      </div>
      
      {/* Row Indicator */}
      <div className="absolute bottom-1 right-1 text-[6px] font-mono opacity-40" style={{ color: colors.primary }}>
        {row + 1}.{col + 1}
      </div>
    </motion.div>
  );
};

// Truth Matrix 4x4 Grid Component
const TruthMatrixGrid = ({ matrixState, isScanning, scanRow, scanCol, isEmergency, tradeStep, crashStep, onCellClick }: TruthMatrixGridProps) => {
  return (
    <div className="grid grid-cols-4 grid-rows-4 gap-2 h-full">
      {matrixState.map((row, rowIndex) =>
        row.map((cell, colIndex) => (
          <TruthMatrixCell
            key={cell.id}
            cell={cell}
            row={rowIndex}
            col={colIndex}
            isScanning={isScanning}
            isCurrentScan={isScanning && scanRow === rowIndex && scanCol === colIndex}
            isEmergency={isEmergency}
            tradeStep={tradeStep}
            crashStep={crashStep}
            onClick={() => onCellClick(cell, rowIndex, colIndex)}
          />
        ))
      )}
    </div>
  );
};

export default function FlareGuardianDashboard() {
  // Chat state now handled by AIChatBox component
  const [isPanicMode, setIsPanicMode] = useState(false);
  const [isScanning, setIsScanning] = useState(false);
  const [frequencyMode, setFrequencyMode] = useState<'REAL-TIME' | 'STABLE'>('REAL-TIME');
  const [isEmergencyMode, setIsEmergencyMode] = useState(false);
  const [plasmaProgress, setPlasmaProgress] = useState(0);
  
  // FTSO Integration
  const { assets: ftsoAssets, loading: ftsoLoading, error: ftsoError } = useAssetMonitorData();
  const [systemStatus, setSystemStatus] = useState({
    ftsoRisk: 'LOW',
    securityLevel: 'HIGH',
    swarmActive: 4,
    teeVerified: true,
    priceChange: 0,
    status: 'NORMAL',
    teeHash: '0x9bf4a8c2d3e5f7a9b1c3d5e7f9a1b3c5d7e9f1a3b5c7d9e1f3a5b7c9d1e3f5a7d83',
    mcpConnected: true,
    guardrailActive: true,
    activeConstraints: [
      { key: 'MAX_SLIPPAGE', value: '0.5%', status: 'ENFORCED' },
      { key: 'TEE_HEARTBEAT', value: 'ACTIVE', status: 'VERIFIED' },
      { key: 'AUTH_SIGNATURE', value: 'REQUIRED', status: 'ENABLED' },
      { key: 'MCP_TIMEOUT', value: '5s', status: 'CONFIGURED' },
    ]
  });
  
  // Generate pitch data with dynamic base price and 24h change
  const analystData = useMemo(() => 
    generatePitchData(
      ftsoAssets[1]?.price || 0,
      ftsoAssets[1]?.change24h || 0
    ), 
    [ftsoLoading, ftsoAssets]
  );
  // Merkle Visualizer permanently in low-frame mode for optimal performance
  const isLowFrameMode = true;
  
  // Plasma Evacuation State
  const [isPlasmaActive, setIsPlasmaActive] = useState(false);
  const [plasmaStep, setPlasmaStep] = useState(0); // 0: Proof, 1: Snapshot, 2: Vault
  
  // Trade Execution State
  const [isExecutingTrade, setIsExecutingTrade] = useState(false);
  const [tradeExecutionStep, setTradeExecutionStep] = useState(-1); // -1: idle, 0: T-3s, 1: T-2s, 2: T-1s, 3: T-0
  
  // Default Portfolio: $100k total, ~60% BTC, ~40% USDT
  const DEFAULT_PORTFOLIO = {
    btc: 60,
    usdt: 40,
    btcValue: 60000,  // ~0.625 BTC at $96k
    usdtValue: 40000,
    total: 100000
  };
  
  const [portfolio, setPortfolio] = useState(DEFAULT_PORTFOLIO);
  const [portfolioHistory, setPortfolioHistory] = useState<typeof DEFAULT_PORTFOLIO[]>([DEFAULT_PORTFOLIO]);
  
  // Market Crash Simulation State
  const [isCrashMode, setIsCrashMode] = useState(false);
  const [simulatedPrice, setSimulatedPrice] = useState<number | null>(null);
  const [crashStep, setCrashStep] = useState(-1); // -1: idle, 0: price drop, 1: AI detect, 2: safety trigger, 3: consensus, 4: HITL
  const [showEmergencyHITL, setShowEmergencyHITL] = useState(false);
  const [hitlCountdown, setHitlCountdown] = useState(30);
  
  // Market Crash Simulation
  const simulateMarketCrash = async (targetPrice: number) => {
    if (isCrashMode) return;
    
    setIsCrashMode(true);
    setSimulatedPrice(targetPrice);
    setIsPlasmaActive(true);
    setPlasmaStep(1); // Show emergency exit preparation
    
    // Step 0: Price drops
    setCrashStep(0);
    await new Promise(r => setTimeout(r, 800));
    
    // Step 1: AI detects crash - Row 2 flashes red
    setCrashStep(1);
    const crashLog = {
      timestamp: new Date().toISOString(),
      level: 'CRITICAL' as const,
      message: `[CRITICAL] Price drop detected! BTC fell to $${targetPrice.toLocaleString()}. Below threshold. Suggesting IMMEDIATE SELL to protect assets.`
    };
    setAiLogEntries(prev => [...prev, crashLog]);
    await new Promise(r => setTimeout(r, 1000));
    
    // Step 2: Safety triggers - Row 3 flashes
    setCrashStep(2);
    await new Promise(r => setTimeout(r, 1000));
    
    // Step 3: Consensus reached - Row 4
    setCrashStep(3);
    await new Promise(r => setTimeout(r, 800));
    
    // Step 4: HITL - Show emergency panel
    setCrashStep(4);
    setShowEmergencyHITL(true);
    setHitlCountdown(30);
    
    // Start countdown
    const countdownInterval = setInterval(() => {
      setHitlCountdown(prev => {
        if (prev <= 1) {
          clearInterval(countdownInterval);
          handleAbortCrash();
          return 0;
        }
        return prev - 1;
      });
    }, 1000);
  };
  
  // Confirm crash sell
  const handleConfirmCrashSell = async () => {
    setShowEmergencyHITL(false);
    
    // Execute sell - clear BTC, fill USDT
    const btcToSell = portfolio.btcValue;
    const newUsdtValue = portfolio.usdtValue + btcToSell;
    
    const newPortfolio = {
      btc: 0,
      usdt: 100,
      btcValue: 0,
      usdtValue: newUsdtValue,
      total: newUsdtValue
    };
    
    setPortfolio(newPortfolio);
    setPortfolioHistory(prev => [...prev, newPortfolio]);
    
    // Add log
    const txHash = '0x' + Array.from({length: 64}, (_, i) => '0123456789ABCDEF'[Math.floor(Math.sin(Date.now() + i) * 10000) % 16]).join('');
    const sellLog = {
      timestamp: new Date().toISOString(),
      level: 'EXEC' as const,
      message: `EMERGENCY SELL ALL BTC at $${simulatedPrice?.toLocaleString()} | Converted to USDT | Tx: ${txHash.slice(0, 16)}...`
    };
    setAiLogEntries(prev => [...prev, sellLog]);
    
    // Reset
    await new Promise(r => setTimeout(r, 2000));
    setCrashStep(-1);
    setIsCrashMode(false);
    setSimulatedPrice(null);
    setIsPlasmaActive(false);
    setPlasmaStep(0);
  };
  
  // Abort crash
  const handleAbortCrash = async () => {
    setShowEmergencyHITL(false);
    
    // Add abort log
    const abortLog = {
      timestamp: new Date().toISOString(),
      level: 'WARN' as const,
      message: `[USER] Emergency Sell Aborted. Market volatility ignored.`
    };
    setAiLogEntries(prev => [...prev, abortLog]);
    
    // Reset
    setCrashStep(-1);
    setIsCrashMode(false);
    setSimulatedPrice(null);
    setIsPlasmaActive(false);
    setPlasmaStep(0);
  };
  
  // Trigger Emergency Exit from AI Chat (for dangerous transactions)
  const triggerEmergencyExit = () => {
    setIsPlasmaActive(true);
    setPlasmaStep(1);
    handlePanic();
    
    // Add log entry
    const exitLog = {
      timestamp: new Date().toISOString(),
      level: 'CRITICAL' as const,
      message: '[AI COMMAND] Dangerous transaction detected - Emergency Exit activated automatically'
    };
    setAiLogEntries(prev => [...prev, exitLog]);
  };
  
  // Auto-reset Plasma state after 10 seconds
  useEffect(() => {
    if (isPlasmaActive) {
      const timer = setTimeout(() => {
        setIsPlasmaActive(false);
        setPlasmaStep(0);
      }, 10000); // 10 seconds
      
      return () => clearTimeout(timer);
    }
  }, [isPlasmaActive]);
  
  // Process Chatbox Commands
  const processChatCommand = (message: string) => {
    const lowerMsg = message.toLowerCase().trim();
    
    // Simulate Market Failure Command
    if (lowerMsg.includes('simulate') && (lowerMsg.includes('market') || lowerMsg.includes('crash') || lowerMsg.includes('failure'))) {
      console.log('[COMMAND] Simulating market failure...');
      
      // Add log entry
      setAiLogEntries(prev => [...prev, {
        id: Date.now(),
        timestamp: new Date().toLocaleTimeString('en-US', { hour12: false }),
        level: 'WARN',
        message: '[COMMAND] User requested market failure simulation. Initiating emergency escape protocol...'
      }]);
      
      // Trigger crash simulation with 30% price drop
      const currentPrice = 96000; // Approximate current price
      const crashPrice = Math.floor(currentPrice * 0.7); // 30% drop
      simulateMarketCrash(crashPrice);
      
      return true; // Command processed
    }
    
    return false; // Not a command, process as normal message
  };
  
  // DeepSeek Manual Pulse & Budget Shield State Management
  const [aiRowState, setAiRowState] = useState({
    status: 'standby' as 'standby' | 'loading' | 'loaded',
    lastPrice: 0,
    lastReasoning: null as any,
    error: null as string | null
  });
  
  // Static Placeholder Data for Standby State
  const STANDBY_DATA = {
    trend: {
      status: 'standby',
      reasoning: 'AI analysis on standby. Click "Refresh Insight" or use Chatbox to trigger analysis.',
      prediction: 'PENDING',
      confidence: '--',
      lastUpdated: null,
      model: 'deepseek-chat',
      temperature: 0.3
    },
    sentiment: {
      status: 'standby',
      reasoning: 'Sentiment analysis module idle. Waiting for manual trigger.',
      score: '--',
      sentiment: 'PENDING',
      lastUpdated: null,
      model: 'deepseek-chat'
    },
    confidence: {
      status: 'standby',
      reasoning: 'Confidence calculation pending manual trigger.',
      score: '--',
      factors: ['Awaiting analysis...'],
      lastUpdated: null,
      model: 'deepseek-chat'
    },
    model: {
      status: 'standby',
      reasoning: 'DeepSeek API ready. Temperature: 0.3 (stable mode).',
      version: 'deepseek-chat',
      temperature: 0.3,
      lastUpdated: null
    }
  };
  
  // Hardcoded Fallback Data (guaranteed to work)
  const FALLBACK_DATA = {
    trend: {
      status: 'loaded',
      prediction: 'NEUTRAL',
      confidence: 0.50,
      reasoning: 'Market data loaded from fallback. Using default neutral analysis.',
      lastUpdated: new Date().toISOString(),
      model: 'fallback',
      temperature: 0.3
    },
    sentiment: {
      status: 'loaded',
      score: 0.50,
      sentiment: 'NEUTRAL',
      reasoning: 'Sentiment analysis using fallback data.',
      lastUpdated: new Date().toISOString(),
      model: 'fallback'
    },
    confidence: {
      status: 'loaded',
      score: 0.50,
      factors: ['Fallback mode', 'Default values', 'No API call'],
      lastUpdated: new Date().toISOString(),
      model: 'fallback'
    },
    model: {
      status: 'loaded',
      version: 'fallback-v1',
      temperature: 0.3,
      lastUpdated: new Date().toISOString()
    }
  };
  
  // Load mock scenario by ID
  const loadMockScenario = async (scenarioId: string): Promise<any> => {
    try {
      const response = await fetch('/data/mock_scenarios.json');
      const data = await response.json();
      const scenario = data.scenarios.find((s: any) => s.id === scenarioId);
      
      if (scenario) {
        return {
          trend: { ...scenario.trend, status: 'loaded', lastUpdated: new Date().toISOString(), model: 'mock-scenario', temperature: 0.3 },
          sentiment: { ...scenario.sentiment, status: 'loaded', lastUpdated: new Date().toISOString(), model: 'mock-scenario' },
          confidence: { ...scenario.confidence, status: 'loaded', lastUpdated: new Date().toISOString(), model: 'mock-scenario' },
          model: { status: 'loaded', version: 'mock-scenario', temperature: 0.3, lastUpdated: new Date().toISOString() },
          price: scenario.price
        };
      }
      return FALLBACK_DATA;
    } catch (error) {
      console.error('Failed to load scenario:', error);
      return FALLBACK_DATA;
    }
  };
  
  // Load mock reasoning data (Budget Shield Fallback)
  const loadMockReasoning = async (price: number): Promise<any> => {
    try {
      const response = await fetch('/data/mock_reasoning.json');
      const mockData = await response.json();
      
      // Find matching price range in cached responses
      const cached = mockData.cachedResponses.find(
        (r: any) => price >= r.priceRange.min && price <= r.priceRange.max
      );
      
      if (cached) {
        return {
          trend: { ...mockData.trend, ...cached.trend, status: 'loaded', lastUpdated: cached.timestamp, model: 'deepseek-chat', temperature: 0.3 },
          sentiment: { ...mockData.sentiment, ...cached.sentiment, status: 'loaded', lastUpdated: cached.timestamp, model: 'deepseek-chat' },
          confidence: { ...mockData.confidence, ...cached.confidence, status: 'loaded', lastUpdated: cached.timestamp, model: 'deepseek-chat' },
          model: { ...mockData.model, status: 'loaded', lastUpdated: cached.timestamp, version: 'deepseek-chat', temperature: 0.3 }
        };
      }
      
      // Return standby state if no match
      return {
        trend: { ...mockData.trend, model: 'deepseek-chat', temperature: 0.3 },
        sentiment: mockData.sentiment,
        confidence: mockData.confidence,
        model: { ...mockData.model, version: 'deepseek-chat', temperature: 0.3 }
      };
    } catch (error) {
      console.error('Failed to load mock reasoning:', error);
      // Return fallback data as ultimate fallback
      return FALLBACK_DATA;
    }
  };
  
  // Update AI Row with reasoning data
  const updateAiRowWithReasoning = (reasoningData: any) => {
    setTruthMatrixState(prev => {
      const newState = [...prev];
      // Row 2 (AI): TREND, SENT, CONF, MODEL
      newState[1][0] = { ...newState[1][0], data: { ...newState[1][0].data, ...reasoningData.trend } };
      newState[1][1] = { ...newState[1][1], data: { ...newState[1][1].data, ...reasoningData.sentiment } };
      newState[1][2] = { ...newState[1][2], data: { ...newState[1][2].data, ...reasoningData.confidence } };
      newState[1][3] = { ...newState[1][3], data: { ...newState[1][3].data, ...reasoningData.model } };
      return newState;
    });
  };
  
  // Manual Pulse: Trigger AI analysis (Mock Only Mode with Safety Timeout)
  const triggerAiAnalysis = async (currentPrice: number, scenarioId?: string) => {
    // Prevent multiple simultaneous calls
    if (aiRowState.status === 'loading') return;
    
    setAiRowState({ status: 'loading', lastPrice: currentPrice, lastReasoning: null, error: null });
    
    // Safety Timeout: Force complete after 800ms max
    const safetyTimeout = setTimeout(() => {
      console.log('[Safety Timeout] Forcing state completion');
      setAiRowState(prev => ({ ...prev, status: 'loaded' }));
    }, 800);
    
    try {
      let reasoningData;
      
      if (scenarioId) {
        // Use preset scenario (skip all API logic)
        reasoningData = await loadMockScenario(scenarioId);
        if (reasoningData.price) {
          setSimulatedPrice(reasoningData.price);
        }
      } else {
        // Use mock reasoning based on price
        reasoningData = await loadMockReasoning(currentPrice);
      }
      
      // Validate data - use fallback if undefined
      if (!reasoningData || !reasoningData.trend) {
        console.warn('[Validation] Invalid data, using fallback');
        reasoningData = FALLBACK_DATA;
      }
      
      // Update AI Row with data
      updateAiRowWithReasoning(reasoningData);
      
      // GUARANTEED STATE COMPLETION
      setAiRowState({
        status: 'loaded',
        lastPrice: currentPrice,
        lastReasoning: reasoningData,
        error: null
      });
      
      // Add log
      const log = {
        timestamp: new Date().toISOString(),
        level: 'AI' as const,
        message: scenarioId 
          ? `[SCENARIO: ${scenarioId.toUpperCase()}] Trend: ${reasoningData.trend.prediction}, Confidence: ${reasoningData.trend.confidence}`
          : `[MOCK] Trend: ${reasoningData.trend.prediction}, Confidence: ${reasoningData.trend.confidence}`
      };
      setAiLogEntries(prev => [...prev, log]);
      
    } catch (error) {
      console.error('[Analysis Error]:', error);
      // Guaranteed completion even on error
      updateAiRowWithReasoning(FALLBACK_DATA);
      setAiRowState({
        status: 'loaded',
        lastPrice: currentPrice,
        lastReasoning: FALLBACK_DATA,
        error: 'Using fallback data'
      });
    } finally {
      // Clear safety timeout
      clearTimeout(safetyTimeout);
    }
  };
  
  // Initialize AI Row with standby state (Static Placeholder)
  useEffect(() => {
    updateAiRowWithReasoning(STANDBY_DATA);
  }, []);
  
  // Auto-update FTSO Row only (Row 1) - NO AI auto-triggering
  useEffect(() => {
    const interval = setInterval(() => {
      const currentPrice = simulatedPrice || 96201.50;
      
      // Update Row 1 (Data) with new price only
      setTruthMatrixState(prev => {
        const newState = [...prev];
        newState[0][0] = { 
          ...newState[0][0], 
          data: { ...newState[0][0].data, price: currentPrice, timestamp: new Date().toISOString() } 
        };
        return newState;
      });
      
      // NOTE: AI Row (Row 2) does NOT auto-update. Manual Pulse only.
      // Users must click "Refresh Insight" or use Chatbox commands.
      
    }, 5000); // Update every 5 seconds
    
    return () => clearInterval(interval);
  }, [simulatedPrice]);
  
  // Trade Execution Ignition Flow
  const executeTrade = async (btcAmount: number, price: number) => {
    if (isExecutingTrade) return;
    
    setIsExecutingTrade(true);
    const totalCost = btcAmount * price;
    
    // T-3s: Data & AI Sync - Row 1 & 2 flash
    setTradeExecutionStep(0);
    await new Promise(r => setTimeout(r, 1000));
    
    // T-2s: Safety Check - Row 3 enforces
    setTradeExecutionStep(1);
    await new Promise(r => setTimeout(r, 1000));
    
    // T-1s: Consensus & Sign - Row 4 all green
    setTradeExecutionStep(2);
    await new Promise(r => setTimeout(r, 1000));
    
    // T-0: Execution
    setTradeExecutionStep(3);
    
    // Update portfolio with animation
    const newBtcValue = portfolio.btcValue + totalCost;
    const newUsdtValue = portfolio.usdtValue - totalCost;
    const newTotal = newBtcValue + newUsdtValue;
    const newBtcPercent = Math.round((newBtcValue / newTotal) * 100);
    const newUsdtPercent = 100 - newBtcPercent;
    
    const newPortfolio = {
      btc: newBtcPercent,
      usdt: newUsdtPercent,
      btcValue: newBtcValue,
      usdtValue: newUsdtValue,
      total: newTotal
    };
    
    setPortfolio(newPortfolio);
    setPortfolioHistory(prev => [...prev, newPortfolio]);
    
    // Add log entry
    const txHash = '0x' + Array.from({length: 64}, (_, i) => '0123456789ABCDEF'[Math.floor(Math.sin(Date.now() + i + 1000) * 10000) % 16]).join('');
    const newLog = {
      timestamp: new Date().toISOString(),
      level: 'EXEC' as const,
      message: `Buy ${btcAmount} BTC at $${price.toLocaleString()} | TEE-Signed | Tx: ${txHash.slice(0, 16)}...`
    };
    setAiLogEntries(prev => [...prev, newLog]);
    
    // Reset after execution
    await new Promise(r => setTimeout(r, 2000));
    setTradeExecutionStep(-1);
    setIsExecutingTrade(false);
  };
  
  // Revert portfolio to previous state or default
  const revertPortfolio = (toDefault: boolean = false) => {
    if (toDefault) {
      setPortfolio(DEFAULT_PORTFOLIO);
      setPortfolioHistory([DEFAULT_PORTFOLIO]);
    } else if (portfolioHistory.length > 1) {
      // Revert to previous state
      const previousPortfolio = portfolioHistory[portfolioHistory.length - 2];
      setPortfolio(previousPortfolio);
      setPortfolioHistory(prev => prev.slice(0, -1));
    }
  };
  
  // 浮动面板状态
  const [floatingPanel, setFloatingPanel] = useState<{
    isOpen: boolean;
    content: string;
    title: string;
    position: { x: number; y: number };
  } | null>(null);
  
  // Human-in-the-Loop Approval State
  const [approvalModal, setApprovalModal] = useState<{
    isOpen: boolean;
    evidenceChain: any;
    strategy: string;
    isScanning: boolean;
    scanProgress: number;
  }>({
    isOpen: false,
    evidenceChain: null,
    strategy: '',
    isScanning: false,
    scanProgress: 0
  });
  
  // Truth Matrix Freeze State (for HITL)
  const [isTruthMatrixFrozen, setIsTruthMatrixFrozen] = useState(false);
  
  // Swarm运行状态
  const [isRunningSwarm, setIsRunningSwarm] = useState(false);
  const [swarmStatus, setSwarmStatus] = useState({
    currentStage: '',
    completedStages: 0,
    totalStages: 4,
    stageProgress: {
      s: 'waiting',
      A: 'waiting', 
      G: 'waiting',
      E: 'waiting'
    }
  });
  
  // Mock Mode: Force Consensus with Sequential Unlock
  const USE_REAL_AI = true; // Set to true to enable real API calls
  
  // Run Swarm in Mock Mode (Sequential Unlock Animation)
  const runSwarmMock = async () => {
    if (isRunningSwarm) return;
    
    setIsRunningSwarm(true);
    setIsTruthMatrixScanning(true);
    
    // Reset all to waiting first
    setSwarmStatus({
      currentStage: 'Sentry',
      completedStages: 0,
      totalStages: 4,
      stageProgress: { s: 'waiting', A: 'waiting', G: 'waiting', E: 'waiting' }
    });
    
    // T+100ms: Row 1 (Data) lights up
    await new Promise(r => setTimeout(r, 100));
    setTruthMatrixState(prev => {
      const newState = [...prev];
      newState[0] = newState[0].map(cell => ({ ...cell, status: 'verified' as const }));
      return newState;
    });
    setSwarmStatus(prev => ({ ...prev, stageProgress: { ...prev.stageProgress, s: 'success' }, completedStages: 1 }));
    
    // T+400ms: Row 2 (AI/DeepSeek) lights up
    await new Promise(r => setTimeout(r, 300));
    setTruthMatrixState(prev => {
      const newState = [...prev];
      newState[1] = newState[1].map(cell => ({ ...cell, status: 'verified' as const }));
      return newState;
    });
    setSwarmStatus(prev => ({ ...prev, currentStage: 'Analyst', stageProgress: { ...prev.stageProgress, A: 'success' }, completedStages: 2 }));
    
    // T+600ms: Row 3 (Safety) lights up
    await new Promise(r => setTimeout(r, 200));
    setTruthMatrixState(prev => {
      const newState = [...prev];
      newState[2] = newState[2].map(cell => ({ ...cell, status: 'verified' as const }));
      return newState;
    });
    setSwarmStatus(prev => ({ ...prev, currentStage: 'Guardrail', stageProgress: { ...prev.stageProgress, G: 'success' }, completedStages: 3 }));
    
    // T+800ms: Row 4 (Consensus) lights up + unlock execute
    await new Promise(r => setTimeout(r, 200));
    setTruthMatrixState(prev => {
      const newState = [...prev];
      newState[3] = newState[3].map(cell => ({ ...cell, status: 'verified' as const }));
      return newState;
    });
    setSwarmStatus(prev => ({ ...prev, currentStage: 'Executor', stageProgress: { ...prev.stageProgress, E: 'success' }, completedStages: 4 }));
    
    // Emit completion event
    window.dispatchEvent(new CustomEvent('SWARM_MOCK_COMPLETE', { detail: { timestamp: Date.now() } }));
    
    // Add log
    const log = {
      timestamp: new Date().toISOString(),
      level: 'INFO' as const,
      message: '[SWARM] Mock consensus achieved in 800ms. All 4 stages verified.'
    };
    setAiLogEntries(prev => [...prev, log]);
    
    // Stop scanning animation
    setIsTruthMatrixScanning(false);
    setIsRunningSwarm(false);
  };
  
  // Truth Matrix 4x4 Grid State - Refactored with new labels (SSR-safe with deterministic seeds)
  const [truthMatrixState, setTruthMatrixState] = useState<TruthMatrixCell[][]>([
    // Row 1: Data Layer (Ice Blue) - seeds 1-4
    [
      { id: 'ftso', label: 'FTSO', status: 'verified', value: true, data: { price: 96201.50, source: 'CoinGecko', feedId: '0x014254432f555344', timestamp: new Date().toISOString(), confidence: 0.987, status: 'live' }, miniChart: generateMiniChart('up', 1), hexCode: generateHexCode(1) },
      { id: 'mcp', label: 'MCP', status: 'verified', value: true, data: { source: 'MCP', status: 'synced', latency: '45ms', connections: 12 }, miniChart: generateMiniChart('up', 2), hexCode: generateHexCode(2) },
      { id: 'vol', label: 'VOL', status: 'verified', value: true, data: { volatility: 2.34, threshold: 5.0, status: 'normal', window: '24h' }, miniChart: generateMiniChart('neutral', 3), hexCode: generateHexCode(3) },
      { id: 'fresh', label: 'FRESH', status: 'verified', value: true, data: { age: '2.1s', maxAge: '30s', status: 'fresh', source: 'FTSOv2' }, miniChart: generateMiniChart('up', 4), hexCode: generateHexCode(4) }
    ],
    // Row 2: AI Layer (Deep Purple) - seeds 5-8
    [
      { id: 'trend', label: 'TREND', status: 'verified', value: true, data: { direction: 'UP', confidence: 0.89, model: 'DeepSeek-V3', reasoning: 'Price action shows higher highs, volume increasing', status: 'bullish' }, miniChart: generateMiniChart('up', 5), hexCode: generateHexCode(5) },
      { id: 'sent', label: 'SENT', status: 'verified', value: true, data: { sentiment: 'BULLISH', score: 0.76, sources: 5, trend: 'improving', status: 'positive' }, miniChart: generateMiniChart('up', 6), hexCode: generateHexCode(6) },
      { id: 'conf', label: 'CONF', status: 'verified', value: true, data: { confidence: 89, threshold: 80, status: 'high', aggregation: 'weighted' }, miniChart: generateMiniChart('up', 7), hexCode: generateHexCode(7) },
      { id: 'model', label: 'MODEL', status: 'verified', value: true, data: { model: 'DeepSeek', version: 'v3.1', status: 'online', latency: '234ms' }, miniChart: generateMiniChart('up', 8), hexCode: generateHexCode(8) }
    ],
    // Row 3: Safety Layer (Amber) - seeds 9-12
    [
      { id: 'white', label: 'WHITE', status: 'verified', value: true, data: { check: 'PASS', address: '0x742d...', risk: 'low', verified: true, status: 'approved' }, miniChart: generateMiniChart('up', 9), hexCode: generateHexCode(9) },
      { id: 'thresh', label: 'THRESH', status: 'verified', value: true, data: { threshold: 5.0, current: 2.3, status: 'within_limits', margin: 2.7 }, miniChart: generateMiniChart('neutral', 10), hexCode: generateHexCode(10) },
      { id: 'tee', label: 'TEE', status: 'verified', value: true, data: { attestation: '0x9bf4a8c2d3e5f7a9b1c3d5e7f9a1b3c5d7e9f1a3b5c7d9e1f3a5b7c9d1e3f5a7d83', enclave: 'verified', status: 'valid', provider: 'IntelSGX' }, miniChart: generateMiniChart('up', 11), hexCode: generateHexCode(11) },
      { id: 'guard', label: 'GUARD', status: 'verified', value: true, data: { rules: '4/4', violations: 0, status: 'active', lastCheck: '2s ago' }, miniChart: generateMiniChart('up', 12), hexCode: generateHexCode(12) }
    ],
    // Row 4: Consensus Layer (Emerald) - seeds 13-16
    [
      { id: 'quorum', label: 'QUORUM', status: 'verified', value: true, data: { vote: 'YES', confidence: 0.94, threshold: 0.75, achieved: true, status: 'achieved' }, miniChart: generateMiniChart('up', 13), hexCode: generateHexCode(13) },
      { id: 'sign', label: 'SIGN', status: 'verified', value: true, data: { signatures: '3/4', threshold: 3, status: 'sufficient', scheme: 'BLS' }, miniChart: generateMiniChart('up', 14), hexCode: generateHexCode(14) },
      { id: 'sync', label: 'SYNC', status: 'verified', value: true, data: { sync: 0.98, threshold: 0.95, status: 'synced', nodes: 12 }, miniChart: generateMiniChart('up', 15), hexCode: generateHexCode(15) },
      { id: 'exec', label: 'EXEC', status: 'verified', value: true, data: { status: 'ready', gas: 'optimized', priority: 'high', nonce: 42 }, miniChart: generateMiniChart('up', 16), hexCode: generateHexCode(16) }
    ]
  ]);
  
  // Truth Matrix Detail Modal State
  const [selectedCell, setSelectedCell] = useState<{ cell: TruthMatrixCell; row: number; col: number } | null>(null);
  
  // Truth Matrix scanning animation state
  const [isTruthMatrixScanning, setIsTruthMatrixScanning] = useState(false);
  const [scanProgress, setScanProgress] = useState({ row: -1, col: -1 });
  
  // System Heartbeat - sync all components
  const [heartbeat, setHeartbeat] = useState(0);
  const [lastPriceUpdate, setLastPriceUpdate] = useState(Date.now());
  
  // WebSocket simulation - sync all data sources
  useEffect(() => {
    const heartbeatInterval = setInterval(() => {
      setHeartbeat(prev => prev + 1);
      setLastPriceUpdate(Date.now());
      
      // Simulate price updates triggering heartbeat effect
      const shouldUpdate = Math.random() > 0.7;
      if (shouldUpdate) {
        // Update Truth Matrix hex codes
        setTruthMatrixState(prev => prev.map(row => 
          row.map(cell => ({
            ...cell,
            hexCode: generateHexCode(),
            miniChart: generateMiniChart(Math.sin(Date.now() * 0.001) > 0 ? 'up' : 'down')
          }))
        ));
      }
    }, 3000); // Every 3 seconds
    
    return () => clearInterval(heartbeatInterval);
  }, []);
  
  // Function to animate Truth Matrix scanning - row by row
  const animateTruthMatrixScan = () => {
    setIsTruthMatrixScanning(true);
    setScanProgress({ row: -1, col: -1 });
    
    // Animate row by row (4 rows, 500ms per row = 2 seconds total)
    let currentRow = 0;
    
    const scanRow = () => {
      if (currentRow >= 4) {
        // Scan complete
        setTimeout(() => {
          setIsTruthMatrixScanning(false);
          setScanProgress({ row: -1, col: -1 });
          
          // Update cell statuses based on scan results
          setTruthMatrixState(prev => prev.map((row, rowIdx) => 
            row.map((cell, colIdx) => ({
              ...cell,
              status: Math.random() > 0.2 ? 'verified' : 'warning' as any,
              hexCode: generateHexCode()
            }))
          ));
        }, 500);
        return;
      }
      
      // Light up entire row
      for (let col = 0; col < 4; col++) {
        setTimeout(() => {
          setScanProgress({ row: currentRow, col });
        }, col * 100);
      }
      
      currentRow++;
      setTimeout(scanRow, 500); // Next row after 500ms
    };
    
    scanRow();
  };
  
  // Swarm详情面板状态
  const [swarmDetailPanel, setSwarmDetailPanel] = useState<{
    isOpen: boolean;
    agentId: string;
    position: { x: number; y: number };
  } | null>(null);
  const [aiLogEntries, setAiLogEntries] = useState<any[]>([]);
  const [ftsoData, setFtsoData] = useState([
    { time: "14:30", price: 43200 },
    { time: "14:31", price: 43220 },
    { time: "14:32", price: 43250 },
    { time: "14:33", price: 43280 },
    { time: "14:34", price: 43265 },
  ]);

  // 自动监控报警逻辑和实时数据更新
  useEffect(() => {
    const monitorInterval = setInterval(() => {
      // 模拟价格变化和TEE状态
      const newPriceChange = (Math.random() * 20) - 10; // -10% to +10%
      const newTeeVerified = Math.random() > 0.1; // 90% chance of being verified
      
      setSystemStatus(prev => ({
        ...prev,
        priceChange: newPriceChange,
        teeVerified: newTeeVerified,
        status: (Math.abs(newPriceChange) > 10 || !newTeeVerified) ? 'CRITICAL' : 'NORMAL',
        mcpConnected: Math.random() > 0.05, // 95% uptime
        guardrailActive: Math.random() > 0.02, // 98% active
      }));
      
      // 自动触发紧急状态
      if (Math.abs(newPriceChange) > 10 || !newTeeVerified) {
        setIsPanicMode(true);
        setTimeout(() => setIsPanicMode(false), 5000);
        console.log('!!! AUTO-PANIC TRIGGERED !!!');
      }
    }, 5000);
    
    return () => clearInterval(monitorInterval);
  }, []);
  
  // 增强的历史数据模拟
  const [historicalData, setHistoricalData] = useState([
    { date: '2024-01', price: 42000, volume: 1200 },
    { date: '2024-02', price: 43500, volume: 1350 },
    { date: '2024-03', price: 41800, volume: 1100 },
    { date: '2024-04', price: 44200, volume: 1500 },
    { date: '2024-05', price: 43800, volume: 1400 },
    { date: '2024-06', price: 45100, volume: 1650 },
  ]);
  
  // 实时更新历史数据
  useEffect(() => {
    const historyInterval = setInterval(() => {
      setHistoricalData(prev => {
        const newData = [...prev.slice(1), { 
          date: new Date().toLocaleDateString('en-US', { month: 'short' }), 
          price: 43250 + Math.random() * 2000 - 1000,
          volume: 1000 + Math.random() * 1000
        }];
        return newData;
      });
    }, 10000); // 每10秒更新一次历史数据
    
    return () => clearInterval(historyInterval);
  }, []);
  
  // Fetch real swarm status from backend with error handling
  useEffect(() => {
    const fetchSwarmStatus = async () => {
      try {
        const response = await fetch('http://localhost:8000/api/swarm/status', {
          method: 'GET',
          headers: {
            'Content-Type': 'application/json',
          },
        });
        
        // Check content type before parsing JSON
        const contentType = response.headers.get('content-type');
        if (!contentType || !contentType.includes('application/json')) {
          console.warn('[SWARM] Backend returned non-JSON response:', contentType);
          return;
        }
        
        if (response.ok) {
          const data = await response.json();
          console.log('[SWARM] Status updated:', data.data);
          // TODO: Update swarm agent states based on backend data
        } else {
          console.warn('[SWARM] Backend returned status:', response.status);
        }
      } catch (err) {
        const errorMsg = err instanceof Error ? err.message : 'Unknown error';
        console.warn('[SWARM] Backend not available, using mock data:', errorMsg);
        // Silently fail - backend may not be running
      }
    };
    
    // Initial fetch
    fetchSwarmStatus();
    
    // Poll every 5 seconds (reduced frequency)
    const interval = setInterval(fetchSwarmStatus, 5000);
    return () => clearInterval(interval);
  }, []);
  
  useEffect(() => {
    const interval = setInterval(() => {
      // Deterministic price update for SSR
      const timeSeed = Date.now() % 1000;
      const priceVariation = Math.sin(timeSeed * 0.001) * 50;
      setFtsoData(prev => [...prev.slice(1), { 
        time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }), 
        price: 43250 + priceVariation
      }]);
    }, 3000);
    return () => clearInterval(interval);
  }, []);

  // Chat functionality now handled by AIChatBox component
  
  // Keyboard shortcuts now handled within AIChatBox component
  
  const triggerVisualFeedback = () => {
    const securityLight = document.querySelector('.security-breathing-light');
    if (securityLight) {
      securityLight.classList.add('pulse-once');
      setTimeout(() => {
        securityLight.classList.remove('pulse-once');
      }, 500);
    }
  };
  
  // Chat submission now handled by AIChatBox component

  const handlePanic = () => {
    setIsPanicMode(true);
    setTimeout(() => setIsPanicMode(false), 3000);
    if (confirm('CONFIRM EMERGENCY EVACUATION?')) {
      console.log('!!! EMERGENCY SHUTDOWN TRIGGERED !!!');
      
      // Activate emergency mode
      setIsEmergencyMode(true);
      
      // Simulate Plasma withdrawal process
      let progress = 0;
      const interval = setInterval(() => {
        progress += 5;
        setPlasmaProgress(progress);
        
        if (progress >= 100) {
          clearInterval(interval);
          setTimeout(() => {
            setIsEmergencyMode(false);
            setPlasmaProgress(0);
          }, 3000);
        }
      }, 300);
      
      fetch('http://localhost:8000/api/emergency', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ type: 'panic_switch_triggered' })
      }).catch(err => {
        console.warn('[EMERGENCY] Backend API not available:', err.message);
        // Silently fail - backend may not be running
      });
    }
  };

  const toggleFrequency = () => {
    setFrequencyMode(prev => prev === 'REAL-TIME' ? 'STABLE' : 'REAL-TIME');
  };

  // Handle Run Swarm button click with real-time UI feedback
  const handleRunSwarm = async () => {
    if (isRunningSwarm) return;
    
    // MOCK MODE: Use fast sequential unlock instead of real API
    if (!USE_REAL_AI) {
      console.log('[SWARM] Mock mode enabled - using sequential unlock');
      await runSwarmMock();
      return;
    }
    
    // REAL MODE: Original implementation with API calls
    setIsRunningSwarm(true);
    
    // Start Truth Matrix scanning animation
    animateTruthMatrixScan();
    
    // Reset swarm status
    setSwarmStatus({
      currentStage: 'starting',
      completedStages: 0,
      totalStages: 4,
      stageProgress: {
        s: 'waiting',
        A: 'waiting',
        G: 'waiting',
        E: 'waiting'
      }
    });
    
    // Add initial log entry
    const startTime = new Date().toLocaleTimeString('en-US', { hour12: false });
    setAiLogEntries(prev => [...prev, {
      id: Date.now(),
      timestamp: startTime,
      level: 'INFO',
      message: '[Swarm] Starting agent workflow...'
    }]);
    
    try {
      console.log('[SWARM] Starting swarm workflow...');
      
      // Stage 1: Sentry - Start processing
      setSwarmStatus(prev => ({
        ...prev,
        currentStage: 'sentry',
        completedStages: 0,
        stageProgress: { s: 'processing', A: 'waiting', G: 'waiting', E: 'waiting' }
      }));
      setAiLogEntries(prev => [...prev, {
        id: Date.now(),
        timestamp: new Date().toLocaleTimeString('en-US', { hour12: false }),
        level: 'INFO',
        message: '[Sentry] Fetching market data from FTSO...'
      }]);
      
      // Simulate stage delay for visual feedback
      await new Promise(resolve => setTimeout(resolve, 800));
      
      // Stage 2: Analyst - Start processing
      setSwarmStatus(prev => ({
        ...prev,
        currentStage: 'analyst',
        completedStages: 1,
        stageProgress: { s: 'completed', A: 'processing', G: 'waiting', E: 'waiting' }
      }));
      setAiLogEntries(prev => [...prev, {
        id: Date.now(),
        timestamp: new Date().toLocaleTimeString('en-US', { hour12: false }),
        level: 'INFO',
        message: '[Analyst] Analyzing price trends with AI...'
      }]);
      
      await new Promise(resolve => setTimeout(resolve, 1000));
      
      // Stage 3: Guardrail - Start processing
      setSwarmStatus(prev => ({
        ...prev,
        currentStage: 'guardrail',
        completedStages: 2,
        stageProgress: { s: 'completed', A: 'completed', G: 'processing', E: 'waiting' }
      }));
      setAiLogEntries(prev => [...prev, {
        id: Date.now(),
        timestamp: new Date().toLocaleTimeString('en-US', { hour12: false }),
        level: 'INFO',
        message: '[Guardrail] Validating execution safety...'
      }]);
      
      await new Promise(resolve => setTimeout(resolve, 600));
      
      // Stage 4: Executor - Start processing
      setSwarmStatus(prev => ({
        ...prev,
        currentStage: 'executor',
        completedStages: 3,
        stageProgress: { s: 'completed', A: 'completed', G: 'completed', E: 'processing' }
      }));
      setAiLogEntries(prev => [...prev, {
        id: Date.now(),
        timestamp: new Date().toLocaleTimeString('en-US', { hour12: false }),
        level: 'INFO',
        message: '[Executor] Preparing execution...'
      }]);
      
      // Make actual API call
      const response = await fetch('http://localhost:8000/api/swarm/run', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
      });
      
      // Check content type before parsing JSON
      const contentType = response.headers.get('content-type');
      if (!contentType || !contentType.includes('application/json')) {
        console.warn('[SWARM] Backend returned non-JSON response:', contentType);
        throw new Error('Backend returned non-JSON response');
      }
      
      if (response.ok) {
        const result = await response.json();
        console.log('[SWARM] Workflow result:', result);
        
        // Handle approval pending state - Cinematic HITL Flow
        if (result.status === 'approval_pending') {
          console.log('[SWARM] Approval pending, triggering visual freeze');
          
          // Step 1: Visual Freeze - Truth Matrix turns bright yellow (waiting state)
          setIsTruthMatrixFrozen(true);
          setTruthMatrixState(prev => {
            const newState = [...prev];
            // Set all cells to 'pending' status (yellow)
            for (let i = 0; i < 4; i++) {
              newState[i] = newState[i].map(cell => ({ ...cell, status: 'pending' as const }));
            }
            return newState;
          });
          
          // Add log entry for freeze state
          setAiLogEntries(prev => [...prev, {
            id: Date.now(),
            timestamp: new Date().toLocaleTimeString('en-US', { hour12: false }),
            level: 'INFO',
            message: '[TEE] All 16 cells validated. Entering HITL arbitration state.'
          }]);
          
          // Step 2: Open cinematic approval modal with evidence chain
          setApprovalModal({
            isOpen: true,
            evidenceChain: result.evidence_chain,
            strategy: result.strategy || 'HOLD',
            isScanning: false,
            scanProgress: 0
          });
        } else if (result.status === 'blocked') {
          // Transaction blocked by guardrail
          console.log('[SWARM] Transaction blocked by guardrail');
          
          // Append backend logs to UI
          if (result.logs && Array.isArray(result.logs)) {
            const newLogEntries = result.logs.map((log: string, index: number) => {
              const match = log.match(/\[(\d{2}:\d{2}:\d{2})\]\s*\[([^\]]+)\]\s*(.+)/);
              if (match) {
                const [, timestamp, agent, message] = match;
                return {
                  id: Date.now() + index,
                  timestamp,
                  level: message.includes('ERROR') || message.includes('BLOCK') ? 'ERROR' : 
                         message.includes('WARN') || message.includes('CRITICAL') ? 'WARN' : 'INFO',
                  message: `[${agent}] ${message}`
                };
              }
              return {
                id: Date.now() + index,
                timestamp: new Date().toLocaleTimeString('en-US', { hour12: false }),
                level: 'INFO',
                message: log
              };
            });
            setAiLogEntries(prev => [...prev, ...newLogEntries]);
          }
          
          alert('❌ TRANSACTION BLOCKED BY GUARDRAIL\n\nRisk constraints not met.\nCheck System Audit Log for details.');
        } else {
          // Legacy behavior for backward compatibility
          // Mark all stages as completed
          setSwarmStatus(prev => ({
            ...prev,
            currentStage: 'completed',
            completedStages: 4,
            stageProgress: { s: 'completed', A: 'completed', G: 'completed', E: 'completed' }
          }));
          
          // Append backend logs to UI
          if (result.logs && Array.isArray(result.logs)) {
            const newLogEntries = result.logs.map((log: string, index: number) => {
              const match = log.match(/\[(\d{2}:\d{2}:\d{2})\]\s*\[([^\]]+)\]\s*(.+)/);
              if (match) {
                const [, timestamp, agent, message] = match;
                return {
                  id: Date.now() + index,
                  timestamp,
                  level: message.includes('ERROR') || message.includes('BLOCK') ? 'ERROR' : 
                         message.includes('WARN') || message.includes('CRITICAL') ? 'WARN' : 'INFO',
                  message: `[${agent}] ${message}`
                };
              }
              return {
                id: Date.now() + index,
                timestamp: new Date().toLocaleTimeString('en-US', { hour12: false }),
                level: 'INFO',
                message: log
              };
            });
            setAiLogEntries(prev => [...prev, ...newLogEntries]);
          }
          
          // Show success notification
          const statusEmoji = result.risk_approved ? '✅' : '⚠️';
          alert(`${statusEmoji} SWARM WORKFLOW COMPLETED!\n\nStatus: ${result.execution_status}\nRisk Approved: ${result.risk_approved}\nStrategy: ${result.strategy || 'N/A'}\n\nCheck System Audit Log for detailed execution trace.`);
          
          // Update system status
          setSystemStatus(prev => ({
            ...prev,
            swarmActive: 4,
            status: result.risk_approved ? 'NORMAL' : 'CAUTION'
          }));
        }
      } else {
        console.error('[SWARM] Workflow failed with status:', response.status);
        setAiLogEntries(prev => [...prev, {
          id: Date.now(),
          timestamp: new Date().toLocaleTimeString('en-US', { hour12: false }),
          level: 'ERROR',
          message: '[System] Workflow failed - Backend returned error status'
        }]);
        alert('SWARM WORKFLOW FAILED!\nBackend returned error status. Check System Audit Log for details.');
      }
    } catch (error) {
      console.error('[SWARM] Error running workflow:', error);
      const errorMessage = error instanceof Error ? error.message : 'Unknown error occurred';
      
      setAiLogEntries(prev => [...prev, {
        id: Date.now(),
        timestamp: new Date().toLocaleTimeString('en-US', { hour12: false }),
        level: 'ERROR',
        message: `[System] ERROR: ${errorMessage}`
      }]);
      
      alert(`SWARM WORKFLOW ERROR!\n\nError: ${errorMessage}\n\nMake sure the backend is running on http://localhost:8000`);
    } finally {
      setIsRunningSwarm(false);
      
      // Reset swarm status after 3 seconds
      setTimeout(() => {
        setSwarmStatus({
          currentStage: '',
          completedStages: 0,
          totalStages: 4,
          stageProgress: { s: 'waiting', A: 'waiting', G: 'waiting', E: 'waiting' }
        });
      }, 3000);
    }
  };

  // Handle approval from HITL modal
  const handleApproveTransaction = async () => {
    console.log('[HITL] User approved transaction');
    
    // Start scanning animation
    setApprovalModal(prev => ({ ...prev, isScanning: true }));
    
    // Simulate scan progress
    for (let i = 0; i <= 100; i += 10) {
      setApprovalModal(prev => ({ ...prev, scanProgress: i }));
      await new Promise(r => setTimeout(r, 100));
    }
    
    try {
      // Call execute endpoint
      const executeResponse = await fetch('http://localhost:8000/api/swarm/execute', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
      });
      
      if (executeResponse.ok) {
        const executeResult = await executeResponse.json();
        console.log('[SWARM] Transaction executed:', executeResult);
        
        // Close approval modal
        setApprovalModal({
          isOpen: false,
          evidenceChain: null,
          strategy: '',
          isScanning: false,
          scanProgress: 0
        });
        
        // Unfreeze Truth Matrix and set to verified
        setIsTruthMatrixFrozen(false);
        setTruthMatrixState(prev => {
          const newState = [...prev];
          for (let i = 0; i < 4; i++) {
            newState[i] = newState[i].map(cell => ({ ...cell, status: 'verified' as const }));
          }
          return newState;
        });
        
        // Update logs with execution result
        if (executeResult.logs && Array.isArray(executeResult.logs)) {
          const newLogEntries = executeResult.logs.map((log: string, index: number) => {
            const match = log.match(/\[(\d{2}:\d{2}:\d{2})\]\s*\[([^\]]+)\]\s*(.+)/);
            if (match) {
              const [, timestamp, agent, message] = match;
              return {
                id: Date.now() + index + 1000,
                timestamp,
                level: message.includes('ERROR') || message.includes('BLOCK') ? 'ERROR' : 
                       message.includes('WARN') || message.includes('CRITICAL') ? 'WARN' : 'INFO',
                message: `[${agent}] ${message}`
              };
            }
            return {
              id: Date.now() + index + 1000,
              timestamp: new Date().toLocaleTimeString('en-US', { hour12: false }),
              level: 'INFO',
              message: log
            };
          });
          setAiLogEntries(prev => [...prev, ...newLogEntries]);
        }
        
        // Show success notification
        alert(`✅ INTENT SEALED!\n\nHuman intent successfully fused with AI execution.\nTx Hash: ${executeResult.tx_hash?.slice(0, 20)}...\nStatus: ${executeResult.execution_status}\n\nPhysical-level asset security achieved.`);
      } else {
        console.error('[SWARM] Execution failed');
        alert('TRANSACTION EXECUTION FAILED!\nBackend returned error status.');
      }
    } catch (error) {
      console.error('[HITL] Execution error:', error);
      alert('EXECUTION ERROR!\nFailed to complete transaction.');
    }
  };

  // Handle rejection from HITL modal
  const handleRejectTransaction = () => {
    console.log('[HITL] User rejected transaction');
    
    // Close approval modal
    setApprovalModal({
      isOpen: false,
      evidenceChain: null,
      strategy: '',
      isScanning: false,
      scanProgress: 0
    });
    
    // Unfreeze Truth Matrix
    setIsTruthMatrixFrozen(false);
    
    // Add log entry
    setAiLogEntries(prev => [...prev, {
      id: Date.now(),
      timestamp: new Date().toLocaleTimeString('en-US', { hour12: false }),
      level: 'WARN',
      message: '[HITL] User rejected transaction execution - Human arbiter override'
    }]);
    
    alert('TRANSACTION ABORTED BY HUMAN ARBITER');
  };

  return (
    <>
      <style dangerouslySetInnerHTML={{ __html: customStyles }} />
      <div className={`grid grid-cols-12 grid-rows-6 h-screen w-screen p-4 gap-4 ${isPanicMode ? 'bg-red-950/20 animate-pulse' : 'bg-gradient-to-br from-gray-900 via-black to-gray-900'} overflow-hidden relative`}>
        
        {/* Scanline overlay for cyberpunk effect */}
        <div className="fixed inset-0 pointer-events-none scanline-overlay opacity-30"></div>
        
        {/* Human-in-the-Loop Approval Modal */}
        <AnimatePresence>
          {approvalModal.isOpen && (
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              className="fixed inset-0 z-[100] flex items-center justify-center bg-black/80 backdrop-blur-xl"
            >
              {/* Background glow effect */}
              <div className="absolute inset-0 bg-gradient-to-br from-yellow-500/10 via-transparent to-cyan-500/10" />
              
              <motion.div
                initial={{ scale: 0.8, opacity: 0 }}
                animate={{ scale: 1, opacity: 1 }}
                exit={{ scale: 0.8, opacity: 0 }}
                className="relative w-[600px] max-w-[90vw] bg-[#0a0a0a]/95 border border-yellow-500/50 rounded-2xl p-8 shadow-[0_0_60px_rgba(234,179,8,0.3)]"
              >
                {/* Scan line animation during approval */}
                {approvalModal.isScanning && (
                  <motion.div
                    className="absolute inset-0 bg-gradient-to-b from-transparent via-[#00FF9D]/20 to-transparent h-1"
                    animate={{ top: ['0%', '100%'] }}
                    transition={{ duration: 1, repeat: Infinity, ease: 'linear' }}
                  />
                )}
                
                {/* Header */}
                <div className="text-center mb-6">
                  <motion.div
                    animate={{ opacity: [0.5, 1, 0.5] }}
                    transition={{ duration: 2, repeat: Infinity }}
                    className="inline-flex items-center gap-2 px-4 py-2 bg-yellow-500/10 border border-yellow-500/30 rounded-full mb-4"
                  >
                    <span className="w-2 h-2 bg-yellow-400 rounded-full animate-pulse" />
                    <span className="text-yellow-400 font-mono text-sm tracking-wider">AWAITING HUMAN ARBITER APPROVAL</span>
                  </motion.div>
                  <h2 className="text-2xl font-bold text-white font-mono">TEE ISOLATED ZONE</h2>
                  <p className="text-gray-400 text-sm mt-2">All 16 Truth Matrix cells validated. Evidence chain sealed.</p>
                </div>
                
                {/* Evidence Chain */}
                <div className="space-y-3 mb-6">
                  <div className="text-xs text-gray-500 font-mono uppercase tracking-wider mb-2">Evidence Chain</div>
                  
                  {approvalModal.evidenceChain && (
                    <>
                      {/* Analyst */}
                      <div className="flex items-center gap-3 p-3 bg-black/40 border border-green-500/30 rounded-lg">
                        <div className="w-8 h-8 rounded-full bg-green-500/20 flex items-center justify-center">
                          <span className="text-green-400 text-xs font-mono">A</span>
                        </div>
                        <div className="flex-1">
                          <div className="text-green-400 text-xs font-mono">Analyst Agent - {approvalModal.evidenceChain.analyst?.status}</div>
                          <div className="text-gray-300 text-sm">{approvalModal.evidenceChain.analyst?.insight?.slice(0, 60)}...</div>
                        </div>
                        <div className="text-green-400 text-xs font-mono">{(approvalModal.evidenceChain.analyst?.confidence * 100)?.toFixed(0)}%</div>
                      </div>
                      
                      {/* Strategy */}
                      <div className="flex items-center gap-3 p-3 bg-black/40 border border-cyan-500/30 rounded-lg">
                        <div className="w-8 h-8 rounded-full bg-cyan-500/20 flex items-center justify-center">
                          <span className="text-cyan-400 text-xs font-mono">S</span>
                        </div>
                        <div className="flex-1">
                          <div className="text-cyan-400 text-xs font-mono">Strategy Agent - {approvalModal.evidenceChain.strategy?.status}</div>
                          <div className="text-gray-300 text-sm">Action: <span className="text-[#00FF9D] font-bold">{approvalModal.evidenceChain.strategy?.action}</span></div>
                        </div>
                      </div>
                      
                      {/* Guardrail */}
                      <div className="flex items-center gap-3 p-3 bg-black/40 border border-purple-500/30 rounded-lg">
                        <div className="w-8 h-8 rounded-full bg-purple-500/20 flex items-center justify-center">
                          <span className="text-purple-400 text-xs font-mono">G</span>
                        </div>
                        <div className="flex-1">
                          <div className="text-purple-400 text-xs font-mono">Guardrail Agent - {approvalModal.evidenceChain.guardrail?.status}</div>
                          <div className="text-gray-300 text-sm">{approvalModal.evidenceChain.guardrail?.passed_count}/{approvalModal.evidenceChain.guardrail?.validation_count} constraints passed</div>
                        </div>
                      </div>
                      
                      {/* Executor */}
                      <div className="flex items-center gap-3 p-3 bg-black/40 border border-yellow-500/30 rounded-lg">
                        <div className="w-8 h-8 rounded-full bg-yellow-500/20 flex items-center justify-center">
                          <span className="text-yellow-400 text-xs font-mono">E</span>
                        </div>
                        <div className="flex-1">
                          <div className="text-yellow-400 text-xs font-mono">Executor Agent - {approvalModal.evidenceChain.executor?.status}</div>
                          <div className="text-gray-300 text-sm truncate">TEE: {approvalModal.evidenceChain.executor?.tee_attestation?.slice(0, 20)}...</div>
                        </div>
                      </div>
                    </>
                  )}
                </div>
                
                {/* Progress bar during scan */}
                {approvalModal.isScanning && (
                  <div className="mb-6">
                    <div className="flex justify-between text-xs text-gray-400 font-mono mb-2">
                      <span>SEALING INTENT...</span>
                      <span>{approvalModal.scanProgress}%</span>
                    </div>
                    <div className="h-1 bg-gray-800 rounded-full overflow-hidden">
                      <motion.div
                        className="h-full bg-gradient-to-r from-[#00FF9D] to-cyan-400"
                        initial={{ width: 0 }}
                        animate={{ width: `${approvalModal.scanProgress}%` }}
                        transition={{ duration: 0.1 }}
                      />
                    </div>
                  </div>
                )}
                
                {/* Action Buttons */}
                {!approvalModal.isScanning && (
                  <div className="flex gap-4">
                    <button
                      onClick={handleRejectTransaction}
                      className="flex-1 py-3 px-6 bg-red-500/10 border border-red-500/50 text-red-400 font-mono rounded-lg hover:bg-red-500/20 transition-all"
                    >
                      [ ABORT ]
                    </button>
                    <button
                      onClick={handleApproveTransaction}
                      className="flex-1 py-3 px-6 bg-[#00FF9D]/10 border border-[#00FF9D]/50 text-[#00FF9D] font-mono rounded-lg hover:bg-[#00FF9D]/20 transition-all shadow-[0_0_20px_rgba(0,255,157,0.2)]"
                    >
                      [ APPROVE EXECUTION ]
                    </button>
                  </div>
                )}
                
                {/* Footer text */}
                <div className="mt-6 text-center">
                  <p className="text-xs text-gray-500 font-mono">
                    "By approving, I fuse human intent with AI execution, achieving physical-level asset security."
                  </p>
                </div>
              </motion.div>
            </motion.div>
          )}
        </AnimatePresence>
        
        {/* System Heartbeat Pulse Effect */}
        <motion.div
          className="fixed inset-0 pointer-events-none z-50"
          animate={{
            boxShadow: [
              'inset 0 0 0 0 rgba(0,255,255,0)',
              'inset 0 0 100px 0 rgba(0,255,255,0.05)',
              'inset 0 0 0 0 rgba(0,255,255,0)'
            ]
          }}
          transition={{
            duration: 0.5,
            repeat: Infinity,
            repeatDelay: 2.5,
            ease: "easeOut"
          }}
        />
        
        {/* Heartbeat Indicator */}
        <div className="fixed top-4 right-4 z-50 flex items-center gap-2">
          <motion.div
            className="w-2 h-2 rounded-full bg-cyan-400"
            animate={{
              scale: [1, 1.5, 1],
              opacity: [0.5, 1, 0.5]
            }}
            transition={{
              duration: 0.5,
              repeat: Infinity,
              repeatDelay: 2.5
            }}
          />
          <span className="text-[10px] text-cyan-400 font-mono">SYNC</span>
        </div>
        
        {/* Header with Plasma Evacuation Hub */}
        <div className={`col-span-12 row-span-1 flex items-center justify-between px-6 relative ${isPanicMode ? 'bg-red-950/40 backdrop-blur-xl border border-red-400/60' : 'glassmorphism-card'} ${isPlasmaActive ? 'border-b-2 border-b-red-500 shadow-[0_4px_20px_rgba(239,68,68,0.4)]' : ''}`}>
          <div className="flex items-center space-x-4">
            <motion.div className="w-3 h-3 bg-[#00FF00] rounded-full" animate={{ opacity: [0.5, 1, 0.5] }} transition={{ duration: 2, repeat: Infinity }} />
            <h1 className="text-xl font-mono text-cyan-400">FLARE GUARDIAN</h1>
          </div>
          
          <div className="flex items-center space-x-6">
            {/* Dynamic Slot: Plasma Evacuation Hub */}
            <AnimatePresence>
              {isPlasmaActive ? (
                <motion.div
                  initial={{ width: 0, opacity: 0 }}
                  animate={{ width: 'auto', opacity: 1 }}
                  exit={{ width: 0, opacity: 0 }}
                  transition={{ duration: 0.3 }}
                  className="flex items-center gap-3 overflow-hidden"
                >
                  <div className="flex items-center gap-2 px-3 py-1.5 bg-red-500/10 border border-red-500/30 rounded-lg">
                    <span className="text-[10px] text-red-400 font-mono uppercase tracking-wider">Plasma Evacuation Hub</span>
                    
                    {/* Horizontal Mini-Stepper */}
                    <div className="flex items-center gap-1 ml-2">
                      {/* Step 1: Proof */}
                      <motion.div 
                        className={`flex items-center gap-1 px-2 py-0.5 rounded text-[10px] font-mono ${plasmaStep >= 0 ? 'text-[#00FF9D]' : 'text-amber-500'}`}
                        animate={plasmaStep >= 0 ? { opacity: [0.5, 1, 0.5] } : {}}
                        transition={{ duration: 1.5, repeat: Infinity }}
                      >
                        <span>{plasmaStep > 0 ? '✓' : '🛰️'}</span>
                        <span>Proof</span>
                      </motion.div>
                      
                      <span className="text-gray-500 text-[10px]">➔</span>
                      
                      {/* Step 2: Snapshot */}
                      <motion.div 
                        className={`flex items-center gap-1 px-2 py-0.5 rounded text-[10px] font-mono ${plasmaStep >= 1 ? 'text-[#00FF9D]' : plasmaStep === 0 ? 'text-amber-500' : 'text-gray-600'}`}
                        animate={plasmaStep === 1 ? { opacity: [0.5, 1, 0.5] } : {}}
                        transition={{ duration: 1.5, repeat: Infinity }}
                      >
                        <span>{plasmaStep > 1 ? '✓' : '📸'}</span>
                        <span>Snapshot</span>
                      </motion.div>
                      
                      <span className="text-gray-500 text-[10px]">➔</span>
                      
                      {/* Step 3: Vault */}
                      <motion.div 
                        className={`flex items-center gap-1 px-2 py-0.5 rounded text-[10px] font-mono ${plasmaStep >= 2 ? 'text-[#00FF9D]' : plasmaStep === 1 ? 'text-amber-500' : 'text-gray-600'}`}
                        animate={plasmaStep === 2 ? { opacity: [0.5, 1, 0.5] } : {}}
                        transition={{ duration: 1.5, repeat: Infinity }}
                      >
                        <span>{plasmaStep >= 2 ? '🔒' : '🔓'}</span>
                        <span>Vault</span>
                      </motion.div>
                    </div>
                  </div>
                </motion.div>
              ) : null}
            </AnimatePresence>
            
            {/* Vertical Divider */}
            <div className="w-px h-8 bg-cyan-500/30"></div>
            
            {/* 频率切换控制 */}
            <div className="flex bg-black/30 rounded-lg border border-white/10 p-1">
              <button 
                onClick={() => setFrequencyMode('REAL-TIME')}
                className={`px-3 py-1 rounded font-mono text-xs transition-all ${
                  frequencyMode === 'REAL-TIME' 
                    ? 'bg-cyan-500/30 text-cyan-400 border border-cyan-400/50' 
                    : 'text-gray-400 hover:text-cyan-400'
                }`}
              >
                REAL-TIME (3s)
              </button>
              <button 
                onClick={() => setFrequencyMode('STABLE')}
                className={`px-3 py-1 rounded font-mono text-xs transition-all ${
                  frequencyMode === 'STABLE' 
                    ? 'bg-purple-500/30 text-purple-400 border border-purple-400/50' 
                    : 'text-gray-400 hover:text-purple-400'
                }`}
              >
                STABLE (30s)
              </button>
            </div>
            
            {/* 状态指示灯 */}
            <div className="flex items-center space-x-4">
              <div className="flex items-center space-x-2">
                <div className="w-2 h-2 rounded-full bg-green-500 breathing-light"></div>
                <span className="text-xs text-gray-400 font-mono">TEE VERIFIED</span>
              </div>
              <div className="flex items-center space-x-2">
                <div className="w-2 h-2 rounded-full bg-blue-500 breathing-light"></div>
                <span className="text-xs text-gray-400 font-mono">PLASMA CONNECTED</span>
              </div>
            </div>
            
            {/* Vertical Divider */}
            <div className="w-px h-8 bg-cyan-500/30"></div>
            
            {/* Emergency Exit Button - Nuclear Option */}
            <motion.button 
              className="flex items-center gap-2 px-4 py-2 bg-red-600/20 border-2 border-red-500 rounded-lg text-red-400 text-xs font-mono font-bold hover:bg-red-600/30 transition-all relative overflow-hidden group"
              whileHover={{ scale: 1.05, boxShadow: '0 0 20px rgba(239,68,68,0.5)' }} 
              whileTap={{ scale: 0.95 }}
              onClick={() => {
                setIsPlasmaActive(true);
                handlePanic();
              }}
            >
              {/* Pulsing warning icon */}
              <motion.span 
                className="text-sm"
                animate={{ opacity: [1, 0.3, 1] }}
                transition={{ duration: 1, repeat: Infinity }}
              >
                ⚠️
              </motion.span>
              <span className="relative z-10">EMERGENCY EXIT</span>
              {/* Neon glow effect */}
              <div className="absolute inset-0 bg-gradient-to-r from-red-500/0 via-red-500/20 to-red-500/0 opacity-0 group-hover:opacity-100 transition-opacity" />
            </motion.button>
          </div>
        </div>

        {/* LEFT WING - Asset Monitor, Risk Metrics & Logs */}
        <div className="col-span-3 row-span-5 flex flex-col gap-4 overflow-hidden">
          
          {/* Asset Monitor - Fixed height to prevent overlap */}
          <div className={`${isPanicMode ? 'bg-red-950/40 backdrop-blur-xl border border-red-400/60' : 'glassmorphism-card'} p-4 h-[280px] hide-scrollbar flex-shrink-0`}>
            <h2 className="text-cyan-400 text-sm font-mono mb-3">ASSET MONITOR {ftsoLoading ? '(LOADING...)' : ftsoError ? '(ERROR)' : '(LIVE FTSO)'}</h2>
            {ftsoError && (
              <div className="text-red-400 text-xs font-mono mb-2">
                ⚠️ {ftsoError}
              </div>
            )}
            

            <div className="space-y-2 max-h-[400px] overflow-y-auto hide-scrollbar">
              {ftsoAssets.map(asset => (
                <motion.div 
                  key={asset.symbol} 
                  className="flex flex-row items-center p-2 bg-black/20 rounded border border-cyan-400/10 cursor-pointer" 
                  whileHover={{ backgroundColor: 'rgba(0, 255, 255, 0.1)', borderColor: 'rgba(0, 255, 255, 0.3)', scale: 1.02 }}
                  onClick={(e) => {
                    setFloatingPanel({
                      isOpen: true,
                      title: `${asset.symbol} ASSET DETAILS`,
                      content: `Current Price: $${asset.price.toLocaleString()}\n24h Change: ${asset.change24h >= 0 ? '+' : ''}${asset.change24h}%\n\nThis asset is actively monitored for price fluctuations and market trends.\nReal-time data feeds from multiple exchanges.\nRisk assessment: ${asset.change24h > 5 ? 'HIGH VOLATILITY' : 'STABLE'}.`,
                      position: { x: e.clientX, y: e.clientY }
                    });
                    // 高亮Truth Matrix中的对应数据
                    console.log(`Highlighting ${asset.symbol} in Truth Matrix`);
                  }}
                >
                  <div className={`w-8 h-8 rounded-full bg-gradient-to-br ${
                    asset.symbol === 'BTC' ? 'from-orange-500 to-yellow-500' :
                    asset.symbol === 'ETH' ? 'from-blue-500 to-indigo-500' :
                    'from-cyan-500 to-blue-500'
                  } flex items-center justify-center mr-3`}>
                    <span className="text-white text-xs font-bold">{asset.symbol.charAt(0)}</span>
                  </div>
                  <div className="flex-1">
                    <div className="text-white font-mono text-sm">{asset.symbol}</div>
                    <div className="h-6 w-full mt-1 min-h-[24px]">
                      <ResponsiveContainer width="100%" height="100%">
                        <BarChart 
                          data={
                            Array.isArray(asset.sparklineData) && asset.sparklineData.length > 0 && typeof asset.sparklineData[0] === 'object'
                              ? asset.sparklineData
                              : (asset.sparklineData || []).map((value: any, index: number) => ({
                                  index,
                                  value: typeof value === 'object' ? value.value : value,
                                  opacity: 0.7 + (index / Math.max(1, (asset.sparklineData || []).length - 1)) * 0.3
                                }))
                          }
                          margin={{ top: 0, right: 0, left: 0, bottom: 0 }}
                          barGap={2}
                          barCategoryGap="15%"
                          className="sparse-bar-chart"
                        >
                          <Bar 
                            dataKey="value" 
                            fill={asset.change24h >= 0 ? "#22c55e" : "#ef4444"}
                            radius={[1, 1, 0, 0]}
                            isAnimationActive={false}
                            strokeWidth={0.8}
                          >
                            {(Array.isArray(asset.sparklineData) && asset.sparklineData.length > 0 && typeof asset.sparklineData[0] === 'object' 
                              ? asset.sparklineData 
                              : (asset.sparklineData || []).map((value: number, index: number) => ({
                                  index,
                                  value,
                                  opacity: 0.7 + (index / Math.max(1, (asset.sparklineData || []).length - 1)) * 0.3
                                }))
                            ).map((entry: any, index: number) => (
                              <Cell 
                                key={`cell-${index}`} 
                                fill={asset.change24h >= 0 ? "#22c55e" : "#ef4444"}
                                fillOpacity={entry.opacity || 0.7}
                              />
                            ))}
                          </Bar>
                        </BarChart>
                      </ResponsiveContainer>
                    </div>
                  </div>
                  <div className={`text-right ml-2 relative transition-all duration-500 ${isPlasmaActive ? 'opacity-40' : ''}`}>
                    {/* Glock Effect: Frozen Mode Overlay */}
                    {isPlasmaActive && (
                      <div className="absolute inset-0 flex items-center justify-center -mt-1">
                        <div className="bg-blue-500/10 backdrop-blur-[1px] border border-blue-400/30 rounded px-2 py-0.5">
                          <span className="text-[10px] text-blue-400 font-mono tracking-widest">LOCKED</span>
                        </div>
                      </div>
                    )}
                    <div className={`font-mono font-bold transition-all duration-300 ${isPlasmaActive ? 'text-gray-600' : 'text-[#00FF00]'}`}>
                      ${asset.price.toFixed(2)}
                    </div>
                    <div className={`text-xs font-mono transition-all duration-300 ${isPlasmaActive ? 'text-gray-700' : (asset.change24h >= 0 ? 'text-green-400' : 'text-red-400')}`}>
                      {asset.change24h >= 0 ? '+' : ''}{asset.change24h}%
                    </div>
                  </div>
                </motion.div>
              ))}
            </div>
          </div>

          {/* Risk & Performance Metrics - Separate Panel */}
          <div className={`${isPanicMode ? 'bg-red-950/40 backdrop-blur-xl border border-red-400/60' : 'glassmorphism-card'} p-4 flex-shrink-0`}>
            <h3 className="text-purple-400 text-xs font-mono mb-3 uppercase tracking-wider">Risk & Performance Metrics</h3>
            
            {/* 24h Volatility */}
            <div className="mb-3">
              <div className="flex justify-between items-center mb-1">
                <span className="text-gray-400 text-[10px] font-mono">24h Volatility</span>
                <span className="text-amber-400 text-[10px] font-mono">2.34%</span>
              </div>
              <div className="w-full bg-gray-800 rounded-full h-1.5">
                <motion.div 
                  className="bg-gradient-to-r from-amber-500 to-orange-500 h-1.5 rounded-full"
                  initial={{ width: 0 }}
                  animate={{ width: '23.4%' }}
                  transition={{ duration: 1 }}
                />
              </div>
            </div>
            
            {/* Risk Score */}
            <div className="mb-3">
              <div className="flex justify-between items-center mb-1">
                <span className="text-gray-400 text-[10px] font-mono">Risk Score</span>
                <span className="text-green-400 text-[10px] font-mono">LOW (32/100)</span>
              </div>
              <div className="w-full bg-gray-800 rounded-full h-1.5">
                <motion.div 
                  className="bg-gradient-to-r from-green-500 to-emerald-400 h-1.5 rounded-full"
                  initial={{ width: 0 }}
                  animate={{ width: '32%' }}
                  transition={{ duration: 1, delay: 0.2 }}
                />
              </div>
            </div>
            
            {/* FTSO Drift */}
            <div className="mb-3">
              <div className="flex justify-between items-center mb-1">
                <span className="text-gray-400 text-[10px] font-mono">FTSO Drift</span>
                <span className="text-cyan-400 text-[10px] font-mono">+0.12%</span>
              </div>
              <div className="w-full bg-gray-800 rounded-full h-1.5">
                <motion.div 
                  className="bg-gradient-to-r from-cyan-500 to-blue-500 h-1.5 rounded-full"
                  initial={{ width: 0 }}
                  animate={{ width: '51.2%' }}
                  transition={{ duration: 1, delay: 0.4 }}
                />
              </div>
            </div>
            
            {/* Alpha Indicator */}
            <div className="pt-2 border-t border-purple-400/20">
              <div className="flex items-center justify-between">
                <span className="text-[10px] text-gray-500 font-mono">Alpha Signal</span>
                <div className="flex items-center gap-1">
                  <motion.div
                    className="w-1.5 h-1.5 rounded-full bg-purple-400"
                    animate={{ opacity: [0.3, 1, 0.3] }}
                    transition={{ duration: 2, repeat: Infinity }}
                  />
                  <span className="text-[10px] text-purple-400 font-mono">BULLISH</span>
                </div>
              </div>
            </div>
          </div>

          {/* Audit Log */}
          <div className={`flex-1 ${isPanicMode ? 'bg-red-950/40 backdrop-blur-xl border border-red-400/60' : 'glassmorphism-card'} p-4 overflow-y-auto hide-scrollbar min-h-0`}>
            <h2 className="text-purple-400 text-sm font-mono mb-3">SYSTEM AUDIT LOG</h2>
            <div className="space-y-2 text-xs">
              {[...mockLogs, ...aiLogEntries].slice(-15).map((log, index) => (
                <motion.div 
                  key={`log-${index}-${log.timestamp?.toString() || 'no-time'}-${log.message?.substring(0, 10) || 'no-msg'}`}
                  className="flex space-x-2 p-2 bg-black/20 rounded border border-purple-400/10 cursor-pointer"
                  initial={{ opacity: 0, x: -20 }} 
                  animate={{ opacity: 1, x: 0 }} 
                  transition={{ delay: index * 0.05 }}
                  whileHover={{ backgroundColor: 'rgba(139, 92, 246, 0.1)', scale: 1.02 }}
                  onClick={() => {
                    // 点击日志高亮对应组件
                    console.log(`Highlighting component for log: ${log.message}`);
                    // 这里可以添加具体的高亮逻辑
                  }}
                >
                  <span className="text-gray-500 font-mono">[{log.timestamp?.split('T')[1]?.substring(0,8) || log.timestamp}]</span>
                  <span className={`font-mono px-1 rounded ${
                    log.level === 'INFO' ? 'text-cyan-400 bg-cyan-400/10' : 
                    log.level === 'WARN' ? 'text-yellow-400 bg-yellow-400/10' : 
                    'text-red-400 bg-red-400/10'
                  }`}>
                    {log.level}
                  </span>
                  <span className="text-gray-300 font-mono flex-1">{log.message}</span>
                </motion.div>
              ))}
            </div>
          </div>
        </div>

        {/* CENTRAL AXIS - Truth Matrix - Expanded Size */}
        <div className="col-span-6 row-span-5 grid grid-rows-[3fr_2fr] gap-4">
          
          {/* Truth Matrix - NEW LED-based 4x4 Design */}
          <div className={`${isPanicMode ? 'bg-red-950/40 backdrop-blur-xl border border-red-400/60' : 'glassmorphism-card'} p-4 pb-10 relative overflow-hidden h-full`}>
            {/* Background grid-dot pattern */}
            <div 
              className="absolute inset-0 opacity-30 pointer-events-none"
              style={{
                backgroundImage: 'radial-gradient(circle, #00ffff08 1px, transparent 1px)',
                backgroundSize: '8px 8px'
              }}
            />
            
            {/* Scan line effect */}
            {isTruthMatrixScanning && (
              <motion.div
                className="absolute left-0 right-0 h-8 bg-gradient-to-b from-cyan-400/20 via-cyan-400/40 to-cyan-400/20 pointer-events-none z-10"
                initial={{ top: '0%' }}
                animate={{ top: '100%' }}
                transition={{ duration: 2, ease: 'linear', repeat: Infinity }}
              />
            )}
            
            {/* Header with Color Legend */}
            <div className="relative z-20 flex items-center justify-between mb-3">
              <div className="flex items-center gap-2">
                <div className="w-2 h-2 rounded-full bg-green-400 animate-pulse" />
                <h2 className="text-cyan-400 text-sm font-bold tracking-wider">TRUTH MATRIX</h2>
                {/* AI Status Indicator */}
                <span className={`text-[8px] font-mono px-1.5 py-0.5 rounded ${
                  aiRowState.status === 'standby' ? 'bg-gray-700 text-gray-400' :
                  aiRowState.status === 'loading' ? 'bg-yellow-500/20 text-yellow-400 animate-pulse' :
                  'bg-green-500/20 text-green-400'
                }`}>
                  {aiRowState.status === 'standby' ? 'STANDBY' :
                   aiRowState.status === 'loading' ? 'ANALYZING...' : 'LOADED'}
                </span>
              </div>
              
              {/* Row Color Legend + Refresh Button */}
              <div className="flex items-center gap-3">
                <div className="flex items-center gap-1">
                  <div className="w-2 h-2 rounded-full" style={{ backgroundColor: rowColors[0].primary }} />
                  <span className="text-[8px] text-gray-400 font-mono">DATA</span>
                </div>
                <div className="flex items-center gap-1">
                  <div className="w-2 h-2 rounded-full" style={{ backgroundColor: rowColors[1].primary }} />
                  <span className="text-[8px] text-gray-400 font-mono">AI</span>
                </div>
                <div className="flex items-center gap-1">
                  <div className="w-2 h-2 rounded-full" style={{ backgroundColor: rowColors[2].primary }} />
                  <span className="text-[8px] text-gray-400 font-mono">SAFETY</span>
                </div>
                <div className="flex items-center gap-1">
                  <div className="w-2 h-2 rounded-full" style={{ backgroundColor: rowColors[3].primary }} />
                  <span className="text-[8px] text-gray-400 font-mono">CONSENSUS</span>
                </div>
                
                {/* Manual Pulse Button */}
                <motion.button
                  className={`ml-2 px-2 py-1 rounded text-[9px] font-mono border transition-all ${
                    aiRowState.status === 'loading' 
                      ? 'bg-yellow-500/20 border-yellow-500 text-yellow-400 cursor-not-allowed' 
                      : 'bg-purple-500/20 border-purple-500 text-purple-400 hover:bg-purple-500/30'
                  }`}
                  whileHover={aiRowState.status !== 'loading' ? { scale: 1.05 } : {}}
                  whileTap={aiRowState.status !== 'loading' ? { scale: 0.95 } : {}}
                  onClick={() => triggerAiAnalysis(simulatedPrice || 96201.50)}
                  disabled={aiRowState.status === 'loading'}
                >
                  {aiRowState.status === 'loading' ? '...' : '↻ REFRESH'}
                </motion.button>
              </div>
            </div>
            
            {/* Mock Scenario Buttons */}
            <div className="relative z-20 flex gap-2 mb-2">
              <span className="text-[8px] text-gray-500 font-mono self-center">SCENARIOS:</span>
              {[
                { id: 'bullish', label: '🟢 UP', color: 'green' },
                { id: 'neutral', label: '🟡 HOLD', color: 'yellow' },
                { id: 'bearish', label: '🔴 DOWN', color: 'red' },
                { id: 'crash', label: '⚠️ CRASH', color: 'orange' }
              ].map((scenario) => (
                <motion.button
                  key={scenario.id}
                  className={`px-2 py-0.5 rounded text-[8px] font-mono border transition-all ${
                    aiRowState.status === 'loading'
                      ? 'bg-gray-800 border-gray-700 text-gray-600 cursor-not-allowed'
                      : scenario.color === 'green' ? 'bg-green-500/20 border-green-500 text-green-400 hover:bg-green-500/30' :
                        scenario.color === 'yellow' ? 'bg-yellow-500/20 border-yellow-500 text-yellow-400 hover:bg-yellow-500/30' :
                        scenario.color === 'red' ? 'bg-red-500/20 border-red-500 text-red-400 hover:bg-red-500/30' :
                        'bg-orange-500/20 border-orange-500 text-orange-400 hover:bg-orange-500/30'
                  }`}
                  whileHover={aiRowState.status !== 'loading' ? { scale: 1.05 } : {}}
                  whileTap={aiRowState.status !== 'loading' ? { scale: 0.95 } : {}}
                  onClick={() => triggerAiAnalysis(simulatedPrice || 96201.50, scenario.id)}
                  disabled={aiRowState.status === 'loading'}
                >
                  {scenario.label}
                </motion.button>
              ))}
            </div>
            
            {/* 4x4 Grid Layout */}
            <div className="relative z-20 h-[calc(100%-40px)]">
              <TruthMatrixGrid
                matrixState={truthMatrixState}
                isScanning={isTruthMatrixScanning}
                scanRow={scanProgress.row}
                scanCol={scanProgress.col}
                isEmergency={isPlasmaActive || isPanicMode}
                tradeStep={tradeExecutionStep}
                crashStep={crashStep}
                onCellClick={(cell, row, col) => {
                  setSelectedCell({ cell, row, col });
                }}
              />
            </div>
          </div>

          {/* Swarm Orchestrator - Moved Downward */}
          <div className={`${isPanicMode ? 'bg-red-950/40 backdrop-blur-xl border border-red-400/60' : 'glassmorphism-card'} p-4 relative overflow-hidden`}>
            <div className="flex justify-between items-center mb-3">
              <h2 className="text-white text-sm font-mono cursor-pointer flex items-center gap-2" 
                  onClick={() => alert('SWARM ORCHESTRATOR:\nDistributed AI agent coordination system.\n[S] Sentry: Market monitoring and anomaly detection\n[A] Analyst: Price prediction and trend analysis\n[G] Guardrail: Risk management and safety protocols\n[E] Executor: Trade execution and emergency responses\nAll agents communicate via LangGraph workflow.')}
              >
                SWARM ORCHESTRATOR [LANGGRAPH FLOW]
                {isRunningSwarm && (
                  <span className="text-cyan-400 text-xs font-mono ml-2">
                    [{swarmStatus.completedStages}/{swarmStatus.totalStages}]
                  </span>
                )}
              </h2>
              <motion.button
                onClick={handleRunSwarm}
                disabled={isRunningSwarm}
                whileHover={{ scale: isRunningSwarm ? 1 : 1.05 }}
                whileTap={{ scale: isRunningSwarm ? 1 : 0.95 }}
                className={`px-3 py-1 rounded font-mono text-xs transition-all ${
                  isRunningSwarm 
                    ? 'bg-gray-600 text-gray-400 cursor-not-allowed' 
                    : 'bg-black border border-cyan-400 text-cyan-400 shadow-[0_0_15px_rgba(0,255,255,0.5)] hover:border-fuchsia-500 hover:text-fuchsia-400 hover:shadow-[0_0_20px_rgba(255,0,255,0.7)]'
                }`}
              >
                {isRunningSwarm ? (
                  <span className="flex items-center gap-2">
                    <motion.span
                      animate={{ rotate: 360 }}
                      transition={{ duration: 1, repeat: Infinity, ease: "linear" }}
                    >
                      ⚙
                    </motion.span>
                    RUNNING...
                  </span>
                ) : (
                  '▶ RUN SWARM'
                )}
              </motion.button>
            </div>
            <div className="relative h-full">
              <div className="grid grid-cols-4 gap-3 h-full items-center">
                {mockAgents.map((agent, index) => {
                  // Get current agent status from swarmStatus
                  const agentStatus = swarmStatus.stageProgress[agent.id as keyof typeof swarmStatus.stageProgress];
                  
                  // Determine LED color based on status
                  const getLEDColor = () => {
                    if (agentStatus === 'completed') return 'bg-green-500';
                    if (agentStatus === 'processing') return 'bg-yellow-500';
                    return 'bg-gray-500';
                  };
                  
                  // Determine border color based on status
                  const getBorderColor = () => {
                    if (agentStatus === 'completed') return 'border-green-500/50';
                    if (agentStatus === 'processing') return 'border-yellow-500/80';
                    return agent.status === 'active' ? 'border-cyan-500/50' : 'border-gray-500/30';
                  };
                  
                  // Determine status text
                  const getStatusText = () => {
                    if (agentStatus === 'completed') return 'COMPLETED';
                    if (agentStatus === 'processing') return 'PROCESSING';
                    if (agentStatus === 'waiting') return 'WAITING';
                    return agent.lastSeen;
                  };
                  
                  return (
                  <motion.div
                    key={agent.id}
                    className={`bg-black/20 border rounded p-3 cursor-pointer relative overflow-hidden ${
                      getBorderColor()
                    }`}
                    animate={{
                      scale: agentStatus === 'processing' ? [1, 1.05, 1] : 1,
                      boxShadow: agentStatus === 'processing' 
                        ? ['0 0 0 0 rgba(234, 179, 8, 0)', '0 0 0 8px rgba(234, 179, 8, 0)', '0 0 0 0 rgba(234, 179, 8, 0)']
                        : '0 0 0 0 rgba(0, 0, 0, 0)'
                    }}
                    transition={{
                      duration: 1.5,
                      repeat: agentStatus === 'processing' ? Infinity : 0,
                      ease: "easeInOut"
                    }}
                    whileHover={{ scale: agentStatus === 'processing' ? 1.05 : 1.08 }}
                    onClick={(e) => {
                      // Map agent IDs to full names for the detail panel
                      const agentNameMap: { [key: string]: string } = {
                        's': 'sentry',
                        'A': 'analyst',
                        'G': 'guardrail',
                        'E': 'executor'
                      };
                      
                      // Get agent full name
                      const agentFullName = agentNameMap[agent.id] || agent.id;
                      
                      // Set Swarm detail panel position
                      const rect = e.currentTarget.getBoundingClientRect();
                      setSwarmDetailPanel({
                        isOpen: true,
                        agentId: agentFullName,
                        position: { 
                          x: rect.left + rect.width / 2,
                          y: rect.top - 250  // Position much higher above the agent
                        }
                      });
                    }}
                  >
                    <div className={`absolute inset-0 ${
                      agentStatus === 'processing' ? 'bg-yellow-400/20' :
                      agentStatus === 'completed' ? 'bg-green-400/10' :
                      agent.status === 'active' ? 'bg-cyan-400/10' : 'bg-gray-400/5'
                    }`} />
                    <div className="flex flex-col items-center justify-center h-full relative z-10">
                      {/* LED Status Indicator */}
                      <motion.div 
                        className={`w-3 h-3 rounded-full mb-2 ${
                          getLEDColor()
                        }`}
                        animate={{
                          opacity: agentStatus === 'processing' ? [0.5, 1, 0.5] : 1,
                          scale: agentStatus === 'processing' ? [1, 1.3, 1] : 1
                        }}
                        transition={{
                          duration: 0.8,
                          repeat: agentStatus === 'processing' ? Infinity : 0,
                          ease: "easeInOut"
                        }}
                      />
                      <div className="text-white text-[12px] font-mono font-bold mb-1">{agent.name.split(' ')[0]}</div>
                      <div className={`text-[10px] mb-1 font-mono ${
                        agentStatus === 'completed' ? 'text-green-400' :
                        agentStatus === 'processing' ? 'text-yellow-400' :
                        'text-gray-400'
                      }`}>
                        {getStatusText()}
                      </div>
                      <div className="text-[8px] text-cyan-400/70">CLICK TO EXPAND</div>
                    </div>
                    
                    {/* Data flow connection lines */}
                    {index < mockAgents.length - 1 && (
                      <svg className="absolute top-1/2 right-0 w-3 h-1 transform translate-y-[-50%]" style={{ zIndex: 5 }}>
                        <defs>
                          <linearGradient id={`particleFlow${index}`} x1="0%" y1="0%" x2="100%" y2="0%">
                            <stop offset="0%" stopColor="rgba(0,255,255,0)" />
                            <stop offset="50%" stopColor={agentStatus === 'completed' ? "rgba(34,197,94,0.8)" : "rgba(0,255,255,0.8)"} />
                          </linearGradient>
                        </defs>
                        <motion.line
                          x1="0" y1="50%" x2="100%" y2="50%"
                          stroke={`url(#particleFlow${index})`}
                          strokeWidth="2"
                          animate={{
                            opacity: agentStatus === 'completed' ? [0.5, 1, 0.5] : 0.3
                          }}
                          transition={{
                            duration: 1,
                            repeat: agentStatus === 'completed' ? Infinity : 0,
                            ease: "linear"
                          }}
                        />
                      </svg>
                    )}
                  </motion.div>
                  );
                })}
              </div>
            </div>
          </div>
        </div>

        {/* RIGHT WING - Portfolio, Chat & Security - Aligned with Header */}
        <div className="col-span-3 row-span-5 flex flex-col gap-4">
          
          {/* Portfolio Composition - Real-time Wallet State */}
          <div className={`${isPanicMode ? 'bg-red-950/40 backdrop-blur-xl border border-red-400/60' : 'glassmorphism-card'} p-4 relative overflow-hidden`}>
            <div className="flex justify-between items-center mb-3">
              <h2 className="text-cyan-400 text-sm font-mono">PORTFOLIO COMPOSITION</h2>
              <div className="flex items-center gap-2">
                <div className="w-1.5 h-1.5 rounded-full bg-green-400 animate-pulse" />
                <span className="text-[10px] text-green-400 font-mono">LIVE</span>
              </div>
            </div>
            
            {/* Pie Chart */}
            <div className="flex items-center gap-4">
              <div className="w-24 h-24 relative">
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie
                      data={[
                        { name: 'BTC', value: portfolio.btc, color: '#F59E0B' },
                        { name: 'USDT', value: portfolio.usdt, color: '#10B981' }
                      ]}
                      cx="50%"
                      cy="50%"
                      innerRadius={25}
                      outerRadius={40}
                      paddingAngle={2}
                      dataKey="value"
                      isAnimationActive={true}
                      animationDuration={1000}
                    >
                      <Cell fill="#F59E0B" key={`btc-${portfolio.btc}`} />
                      <Cell fill="#10B981" key={`usdt-${portfolio.usdt}`} />
                    </Pie>
                  </PieChart>
                </ResponsiveContainer>
                {/* Center Label */}
                <div className="absolute inset-0 flex items-center justify-center">
                  <motion.span 
                    className="text-[10px] text-white font-mono"
                    key={portfolio.total}
                    initial={{ scale: 1.5, opacity: 0 }}
                    animate={{ scale: 1, opacity: 1 }}
                    transition={{ duration: 0.3 }}
                  >
                    ${(portfolio.total / 1000).toFixed(0)}K
                  </motion.span>
                </div>
              </div>
              
              {/* Legend */}
              <div className="flex-1 space-y-2">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <div className="w-3 h-3 rounded bg-amber-500" />
                    <span className="text-xs text-gray-300 font-mono">BTC</span>
                  </div>
                  <motion.span 
                    className="text-xs text-amber-400 font-mono"
                    key={portfolio.btc}
                    initial={{ scale: 1.2, color: '#00FF9D' }}
                    animate={{ scale: 1, color: '#F59E0B' }}
                    transition={{ duration: 0.3 }}
                  >
                    {portfolio.btc}%
                  </motion.span>
                </div>
                <div className="w-full bg-gray-800 rounded-full h-1.5">
                  <motion.div 
                    className="bg-amber-500 h-1.5 rounded-full"
                    initial={{ width: 0 }}
                    animate={{ width: `${portfolio.btc}%` }}
                    transition={{ duration: 1, delay: 0.5 }}
                  />
                </div>
                
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <div className="w-3 h-3 rounded bg-emerald-500" />
                    <span className="text-xs text-gray-300 font-mono">USDT</span>
                  </div>
                  <motion.span 
                    className="text-xs text-emerald-400 font-mono"
                    key={portfolio.usdt}
                    initial={{ scale: 1.2, color: '#00FF9D' }}
                    animate={{ scale: 1, color: '#10B981' }}
                    transition={{ duration: 0.3 }}
                  >
                    {portfolio.usdt}%
                  </motion.span>
                </div>
                <div className="w-full bg-gray-800 rounded-full h-1.5">
                  <motion.div 
                    className="bg-emerald-500 h-1.5 rounded-full"
                    initial={{ width: 0 }}
                    animate={{ width: `${portfolio.usdt}%` }}
                    transition={{ duration: 1, delay: 0.7 }}
                  />
                </div>
              </div>
            </div>
            
            {/* Total Equity with Animation */}
            <div className="mt-3 pt-3 border-t border-cyan-500/20">
              <div className="flex justify-between items-center">
                <span className="text-[10px] text-gray-400 font-mono">TOTAL EQUITY</span>
                <motion.span 
                  className="text-lg text-white font-mono font-bold"
                  key={portfolio.total}
                  initial={{ scale: 1.2, color: '#00FF9D' }}
                  animate={{ scale: 1, color: '#FFFFFF' }}
                  transition={{ duration: 0.5 }}
                >
                  ${portfolio.total.toLocaleString()}
                </motion.span>
              </div>
            </div>
            
            {/* Execute Trade Buttons (Demo) */}
            <div className="space-y-2 mt-3">
              <motion.button
                className="w-full py-2 bg-emerald-500/20 border border-emerald-500 rounded text-emerald-400 text-xs font-mono font-bold hover:bg-emerald-500/30 transition-all"
                whileHover={{ scale: 1.02 }}
                whileTap={{ scale: 0.98 }}
                onClick={() => executeTrade(0.1, 96500)}
                disabled={isExecutingTrade}
              >
                {isExecutingTrade ? 'EXECUTING...' : 'BUY 0.1 BTC'}
              </motion.button>
              
              {/* Portfolio Revert Buttons */}
              <div className="flex gap-2">
                <motion.button
                  className="flex-1 py-1.5 bg-gray-700/50 border border-gray-600 rounded text-gray-400 text-[10px] font-mono hover:bg-gray-700/70 transition-all"
                  whileHover={{ scale: 1.02 }}
                  whileTap={{ scale: 0.98 }}
                  onClick={() => revertPortfolio(false)}
                  disabled={portfolioHistory.length <= 1}
                >
                  ↩ UNDO
                </motion.button>
                <motion.button
                  className="flex-1 py-1.5 bg-gray-700/50 border border-gray-600 rounded text-gray-400 text-[10px] font-mono hover:bg-gray-700/70 transition-all"
                  whileHover={{ scale: 1.02 }}
                  whileTap={{ scale: 0.98 }}
                  onClick={() => revertPortfolio(true)}
                >
                  ↺ RESET
                </motion.button>
              </div>
            </div>
          </div>
          
          {/* AI Chat Box with MCP Status Indicator */}
          <div className={`flex-1 ${isPanicMode ? 'bg-red-950/40 backdrop-blur-xl border border-red-400/60' : 'glassmorphism-card'} overflow-hidden relative`}>
            {/* MCP Connection Status Light */}
            <div className="absolute top-2 right-2 z-10 flex items-center gap-2 bg-black/60 px-2 py-1 rounded border border-cyan-400/30">
              <div className="text-[8px] text-cyan-400 font-mono">MCP</div>
              <motion.div 
                className={`w-2 h-2 rounded-full ${
                  systemStatus.mcpConnected ? 'bg-green-400' : 'bg-red-400'
                }`}
                animate={{
                  opacity: systemStatus.mcpConnected ? [1, 0.3, 1] : 1,
                  scale: systemStatus.mcpConnected ? [1, 1.2, 1] : 1
                }}
                transition={{
                  duration: 2,
                  repeat: Infinity,
                  ease: "easeInOut"
                }}
              />
              <div className="text-[8px] text-gray-400 font-mono">
                {systemStatus.mcpConnected ? 'ONLINE' : 'OFFLINE'}
              </div>
            </div>
            
            {isEmergencyMode ? (
              <div className="h-full flex flex-col bg-[#0a0a0a] p-4">
                <div className="text-red-400 font-mono text-sm font-bold mb-4 border-b border-red-500/30 pb-2">
                  🔴 EMERGENCY MODE ACTIVATED
                </div>
                <div className="flex-1 bg-black/50 border border-red-500/30 rounded p-4 font-mono text-green-400 text-sm overflow-y-auto">
                  <div className="mb-4">
                    <div className="text-red-400 mb-2">&gt; INITIATING PLASMA EXIT PROTOCOL...</div>
                    <div className="text-cyan-400 mb-2">&gt; VERIFYING TEE INTEGRITY...</div>
                    <div className="text-green-400 mb-2">&gt; GENERATING PROOF SIGNATURES...</div>
                  </div>
                  
                  <div className="border-t border-red-500/30 pt-4 mt-4">
                    <div className="text-red-400 mb-2">&gt; EXECUTING WITHDRAWAL:</div>
                    <div className="text-yellow-400 mb-2">CALL Plasma_Bridge.withdraw_all(asset_roots, signatures)</div>
                    <div className="text-green-400">&gt; ASSETS TRANSFERRING TO L1...</div>
                  </div>
                </div>
              </div>
            ) : (
              <AIChatBox 
                onSimulateCrash={simulateMarketCrash} 
                onTriggerAnalysis={triggerAiAnalysis}
                onTriggerEmergencyExit={triggerEmergencyExit}
                currentPrice={simulatedPrice || 96201.50}
              />
            )}
          </div>

          {/* Security Enclave - Aligned with Header */}
          <div className={`flex-1 ${isPanicMode ? 'bg-red-950/40 backdrop-blur-xl border border-red-400/60' : 'glassmorphism-card'} p-4 pl-6 relative overflow-hidden security-breathing-light`}>
            <div className={`absolute inset-0 ${isScanning ? 'bg-gradient-to-r from-purple-500/10 to-cyan-500/10' : ''} animate-pulse`} />
            
            {/* Header with Guardrail Status */}
            <div className="flex justify-between items-center mb-3 relative z-10">
              <h2 className="text-red-400 text-sm font-mono">SECURITY ENCLAVE</h2>
              <div className="flex items-center gap-1">
                <div className="text-[8px] text-purple-400 font-mono">GUARDRAIL</div>
                <motion.div 
                  className={`w-2 h-2 rounded-full ${
                    systemStatus.guardrailActive ? 'bg-purple-400' : 'bg-red-400'
                  }`}
                  animate={{
                    opacity: systemStatus.guardrailActive ? [1, 0.3, 1] : 1
                  }}
                  transition={{
                    duration: 1.5,
                    repeat: Infinity
                  }}
                />
              </div>
            </div>
            
            <div className="space-y-4 relative z-10">
              {/* Active Constraint Set - Compact 2-Column Grid */}
              <div className="text-xs text-gray-400">
                <div className="mb-1.5 font-mono text-purple-400 flex items-center justify-between">
                  <span className="text-[10px]">ACTIVE CONSTRAINTS</span>
                  <span className="text-[7px] text-green-400">ENFORCED</span>
                </div>
                <div className="grid grid-cols-2 gap-1">
                  {systemStatus.activeConstraints.map((constraint, idx) => (
                    <motion.div
                      key={constraint.key}
                      className="flex flex-col bg-black/30 px-1.5 py-1 rounded border border-purple-400/20 font-mono"
                      initial={{ opacity: 0, x: -10 }}
                      animate={{ opacity: 1, x: 0 }}
                      transition={{ delay: idx * 0.05 }}
                      whileHover={{ backgroundColor: 'rgba(168, 85, 247, 0.1)' }}
                    >
                      <span className="text-cyan-400 text-[9px]">{constraint.key}</span>
                      <div className="flex items-center justify-between mt-0.5">
                        <span className="text-gray-300 text-[9px]">{constraint.value}</span>
                        <span className="text-[7px] text-green-400">✓</span>
                      </div>
                    </motion.div>
                  ))}
                </div>
                <div className="mt-1 text-[8px] text-gray-500 font-mono italic">
                  • Zero-trust messaging
                </div>
              </div>
              
              {/* TEE Measurement - Compact */}
              <div className="text-xs text-gray-400">
                <div className="mb-1.5 font-mono text-cyan-400 text-[10px]">TEE INTEGRITY</div>
                <motion.div 
                  className="text-cyan-400 font-mono text-[10px] bg-black/30 p-2 rounded border border-cyan-400/20 cursor-pointer relative overflow-hidden"
                  whileHover={{ backgroundColor: 'rgba(0, 255, 255, 0.1)', borderColor: 'rgba(0, 255, 255, 0.4)' }} 
                  onClick={() => {
                    alert('TEE MEASUREMENT:\nThis SHA-256 hash fingerprint verifies the integrity of FlareGuardian core code.\nAny unauthorized modification would change this hash, triggering immediate system halt.\nCURRENT STATUS: VERIFIED ✓');
                    setIsScanning(true);
                    setTimeout(() => setIsScanning(false), 2000);
                  }}
                >
                  <div className="flex justify-between items-center">
                    <span className="text-[9px]">ID: {systemStatus.teeHash.substring(0, 12)}...</span>
                    <div className="w-1.5 h-1.5 rounded-full bg-green-500 breathing-light"></div>
                  </div>
                </motion.div>
                <div className="mt-1 text-[8px] text-purple-400 font-mono">
                  ATTESTED: ODYSSEUS
                </div>
              </div>
              
              {/* Demo Buttons */}
              <div className="space-y-2">
                <motion.button 
                  className="w-full py-1.5 bg-orange-500/20 border border-orange-500 rounded text-orange-400 text-[10px] font-mono hover:bg-orange-500/30 transition-all"
                  whileHover={{ scale: 1.02 }}
                  whileTap={{ scale: 0.98 }}
                  onClick={() => {
                    alert('SIMULATING EXPLOIT: TEE hash compromised!');
                    setIsPanicMode(true);
                    setTimeout(() => setIsPanicMode(false), 3000);
                  }}
                >
                  SIMULATE EXPLOIT
                </motion.button>
                
                <motion.button 
                  className="w-full py-1.5 bg-red-500/20 border border-red-500 rounded text-red-400 text-[10px] font-mono hover:bg-red-500/30 transition-all"
                  whileHover={{ scale: 1.02 }}
                  whileTap={{ scale: 0.98 }}
                  onClick={() => simulateMarketCrash(85000)}
                  disabled={isCrashMode}
                >
                  {isCrashMode ? 'CRASH SIMULATION ACTIVE...' : 'SIMULATE MARKET CRASH'}
                </motion.button>
              </div>
            </div>
          </div>
        </div>
      </div>
      
      {/* Floating Panel Component */}
      <AnimatePresence>
        {floatingPanel?.isOpen && (
          <motion.div
            initial={{ opacity: 0, scale: 0.95 }}
            animate={{ opacity: 1, scale: 1 }}
            exit={{ opacity: 0, scale: 0.95 }}
            transition={{ duration: 0.2 }}
            className="fixed z-50"
            style={{
              left: floatingPanel.position.x,
              top: floatingPanel.position.y,
              transform: 'translate(-50%, -100%)'
            }}
          >
            <div className="bg-slate-900/90 backdrop-blur-md border border-cyan-500/30 rounded-lg p-4 min-w-[300px] max-w-[400px] shadow-2xl">
              <div className="flex justify-between items-center mb-3">
                <h3 className="text-cyan-400 font-mono text-sm font-bold">{floatingPanel.title}</h3>
                <button 
                  onClick={() => setFloatingPanel(null)}
                  className="text-gray-400 hover:text-white transition-colors"
                >
                  ✕
                </button>
              </div>
              <div className="text-gray-300 font-mono text-xs whitespace-pre-line">
                {floatingPanel.content}
              </div>
              <div className="mt-3 pt-3 border-t border-cyan-500/20">
                <div className="text-[8px] text-gray-500 font-mono uppercase tracking-wider">
                  SYSTEM INFORMATION PANEL
                </div>
              </div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
      
      {/* Swarm Detail Panel (Portal) - Upward Pop-up with Z-Index */}
      <AnimatePresence>
        {swarmDetailPanel?.isOpen && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: 20 }}
            transition={{ duration: 0.3 }}
            className="fixed z-[9999]"  /* Maximum z-index to ensure it floats above Truth Matrix */
            style={
              {
                left: swarmDetailPanel.position.x,
                top: swarmDetailPanel.position.y,
                transform: 'translate(-50%, -100%)'  /* Upward pop-up with high positioning */
              }
            }
          >
            <div className="bg-slate-900/95 backdrop-blur-lg border border-cyan-400/50 rounded-lg p-3 min-w-[250px] max-w-[300px] shadow-2xl shadow-cyan-500/20">
              <div className="flex justify-between items-center mb-2">
                <h3 className="text-cyan-400 font-mono text-sm font-bold">
                  {swarmDetailPanel.agentId.toUpperCase()} AGENT
                </h3>
                <button 
                  onClick={() => setSwarmDetailPanel(null)}
                  className="text-gray-400 hover:text-white transition-colors text-lg"
                >
                  ×
                </button>
              </div>
              <div className="text-gray-300 font-mono text-xs space-y-2">
                {swarmDetailPanel.agentId === 'sentry' && (
                  <>
                    <div className="border-b border-cyan-500/30 pb-2">
                      <div className="text-cyan-400 font-bold">[S] SENTRY AGENT</div>
                      <div className="text-cyan-300 text-[10px] mt-1">MARKET MONITORING & ANOMALY DETECTION</div>
                    </div>
                    <div>
                      <div className="text-cyan-400 text-[11px] mb-1">INPUT SOURCES:</div>
                      <div className="ml-2 text-[10px] space-y-1">
                        <div>• FTSO Price Feeds (Real-time)</div>
                        <div>• Exchange Order Books</div>
                        <div>• Whale Movement Tracking</div>
                        <div>• Social Sentiment Analysis</div>
                      </div>
                    </div>
                    <div>
                      <div className="text-cyan-400 text-[11px] mb-1">RECENT DATA SNAPSHOT:</div>
                      <div className="ml-2 text-[10px] space-y-1">
                        <div className="flex justify-between">
                          <span>BTC:</span>
                          <span className="text-green-400">$43,250 (+2.34%)</span>
                        </div>
                        <div className="flex justify-between">
                          <span>ETH:</span>
                          <span className="text-red-400">$2,650 (-1.25%)</span>
                        </div>
                        <div className="flex justify-between">
                          <span>FLR:</span>
                          <span className="text-green-400">$0.025 (+5.67%)</span>
                        </div>
                      </div>
                    </div>
                    <div className="pt-2 border-t border-cyan-500/20">
                      <div className="flex justify-between items-center">
                        <span className="text-green-400 text-[11px]">STATUS:</span>
                        <span className="text-[10px] bg-green-500/20 px-2 py-1 rounded">ACTIVE</span>
                      </div>
                      <div className="text-[10px] mt-1">THRESHOLD: ±5% ALERT TRIGGERED</div>
                      <div className="text-[9px] text-gray-500 mt-1">Last Scan: 2s ago</div>
                    </div>
                  </>
                )}
                {swarmDetailPanel.agentId === 'analyst' && (
                  <>
                    <div className="border-b border-purple-500/30 pb-2">
                      <div className="text-purple-400 font-bold">[A] ANALYST AGENT</div>
                      <div className="text-purple-300 text-[10px] mt-1">PRICE PREDICTION & TREND ANALYSIS</div>
                    </div>
                    <div>
                      <div className="text-purple-400 text-[11px] mb-1">AI PROMPT:</div>
                      <div className="ml-2 text-[10px] text-purple-200">Analyze market sentiment and predict next 15min movement</div>
                    </div>
                    <div>
                      <div className="text-purple-400 text-[11px] mb-1">CHAIN OF THOUGHT:</div>
                      <div className="ml-2 text-[10px] space-y-1">
                        <div>1. Volume analysis shows increasing buying pressure</div>
                        <div>2. RSI at 62 - approaching overbought territory</div>
                        <div>3. Whale movements detected on BTC chain</div>
                        <div>4. Sentiment score: 0.72 (Bullish)</div>
                      </div>
                    </div>
                    <div className="pt-2 border-t border-purple-500/20">
                      <div className="flex justify-between items-center">
                        <span className="text-green-400 text-[11px]">DECISION:</span>
                        <span className="text-[10px] bg-green-500/20 px-2 py-1 rounded">BUY SIGNAL</span>
                      </div>
                      <div className="flex justify-between mt-1">
                        <span className="text-[10px]">CONFIDENCE:</span>
                        <span className="text-purple-400 text-[10px]">85%</span>
                      </div>
                      <div className="text-[9px] text-gray-500 mt-1">Model: gemini-pro-1.5-flash</div>
                    </div>
                  </>
                )}
                {swarmDetailPanel.agentId === 'guardrail' && (
                  <>
                    <div className="border-b border-yellow-500/30 pb-2">
                      <div className="text-yellow-400 font-bold">[G] GUARDRAIL AGENT</div>
                      <div className="text-yellow-300 text-[10px] mt-1">RISK MANAGEMENT & SAFETY PROTOCOLS</div>
                    </div>
                    <div>
                      <div className="text-yellow-400 text-[11px] mb-1">ACTIVE POLICIES:</div>
                      <div className="ml-2 text-[10px] space-y-1">
                        <div className="flex items-center">
                          <span className="text-green-400 mr-2">✓</span>
                          <span>Position limit: ≤20% portfolio</span>
                        </div>
                        <div className="flex items-center">
                          <span className="text-green-400 mr-2">✓</span>
                          <span>Stop-loss: 3% trailing</span>
                        </div>
                        <div className="flex items-center">
                          <span className="text-green-400 mr-2">✓</span>
                          <span>Max drawdown: 8% daily</span>
                        </div>
                        <div className="flex items-center">
                          <span className="text-green-400 mr-2">✓</span>
                          <span>Volatility cap: 15% hourly</span>
                        </div>
                      </div>
                    </div>
                    <div className="pt-2 border-t border-yellow-500/20">
                      <div className="flex justify-between items-center">
                        <span className="text-green-400 text-[11px]">STATUS:</span>
                        <span className="text-[10px] bg-green-500/20 px-2 py-1 rounded">ALL POLICIES PASS</span>
                      </div>
                      <div className="flex justify-between mt-1">
                        <span className="text-[10px]">RISK SCORE:</span>
                        <span className="text-green-400 text-[10px]">LOW (0.23)</span>
                      </div>
                      <div className="text-[9px] text-gray-500 mt-1">Next policy review: 30s</div>
                    </div>
                  </>
                )}
                {swarmDetailPanel.agentId === 'executor' && (
                  <>
                    <div className="border-b border-red-500/30 pb-2">
                      <div className="text-red-400 font-bold">[E] EXECUTOR AGENT</div>
                      <div className="text-red-300 text-[10px] mt-1">TRADE EXECUTION & EMERGENCY RESPONSE</div>
                    </div>
                    <div>
                      <div className="text-red-400 text-[11px] mb-1">PENDING EXECUTION:</div>
                      <div className="ml-2 text-[10px] space-y-1">
                        <div className="flex justify-between">
                          <span>ACTION:</span>
                          <span className="text-green-400">BUY BTC 0.5 units</span>
                        </div>
                        <div className="flex justify-between">
                          <span>COST:</span>
                          <span>$21,625</span>
                        </div>
                        <div className="flex justify-between">
                          <span>SLIPPAGE:</span>
                          <span>0.5% tolerance</span>
                        </div>
                        <div className="flex justify-between">
                          <span>EXECUTION TIME:</span>
                          <span>Immediate</span>
                        </div>
                      </div>
                    </div>
                    <div className="pt-2 border-t border-red-500/20">
                      <div className="flex justify-between items-center">
                        <span className="text-yellow-400 text-[11px]">STATUS:</span>
                        <span className="text-[10px] bg-yellow-500/20 px-2 py-1 rounded">AWAITING APPROVAL</span>
                      </div>
                      <div className="flex justify-between mt-1">
                        <span className="text-[10px]">SECURITY:</span>
                        <span className="text-green-400 text-[10px]">TEE VERIFIED</span>
                      </div>
                      <div className="text-[9px] text-gray-500 mt-1">Authentication: Multi-signature required</div>
                    </div>
                  </>
                )}
              </div>
              <div className="mt-3 pt-3 border-t border-cyan-500/20">
                <div className="text-[8px] text-gray-500 font-mono uppercase tracking-wider">
                  SWARM AGENT DETAIL
                </div>
              </div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
      
      {/* Node Trace Explorer - Enhanced Cell Detail Modal */}
      <AnimatePresence>
        {selectedCell && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            transition={{ duration: 0.2 }}
            className="fixed inset-0 z-[9999] flex items-center justify-center bg-black/70 backdrop-blur-md"
            onClick={() => setSelectedCell(null)}
          >
            <motion.div
              initial={{ opacity: 0, scale: 0.9, y: 20 }}
              animate={{ opacity: 1, scale: 1, y: 0 }}
              exit={{ opacity: 0, scale: 0.9, y: 20 }}
              transition={{ duration: 0.3 }}
              className="bg-slate-900/95 backdrop-blur-xl border-2 rounded-xl p-6 min-w-[500px] max-w-[600px] shadow-2xl"
              style={{ 
                borderColor: rowColors[selectedCell.row as keyof typeof rowColors]?.primary || '#00FFFF',
                boxShadow: `0 0 40px ${rowColors[selectedCell.row as keyof typeof rowColors]?.glow || 'rgba(0,255,255,0.3)'}`
              }}
              onClick={(e) => e.stopPropagation()}
            >
              {/* Header with Row Color Indicator */}
              <div className="flex justify-between items-center mb-4">
                <div className="flex items-center gap-3">
                  <div 
                    className="w-4 h-4 rounded animate-pulse"
                    style={{ backgroundColor: rowColors[selectedCell.row as keyof typeof rowColors]?.primary }}
                  />
                  <div>
                    <h3 className="text-white font-mono text-lg font-bold">
                      {selectedCell.cell.label}
                    </h3>
                    <span className="text-[10px] font-mono opacity-60" style={{ color: rowColors[selectedCell.row as keyof typeof rowColors]?.primary }}>
                      {rowColors[selectedCell.row as keyof typeof rowColors]?.name} Layer • Node [{selectedCell.row},{selectedCell.col}]
                    </span>
                  </div>
                </div>
                <button 
                  onClick={() => setSelectedCell(null)}
                  className="text-gray-400 hover:text-white transition-colors text-xl"
                >
                  ✕
                </button>
              </div>
              
              {/* Status & Timestamp */}
              <div className="flex items-center gap-3 mb-4">
                <span 
                  className="inline-block px-3 py-1 rounded-full text-xs font-mono font-bold uppercase tracking-wider border"
                  style={{ 
                    backgroundColor: `${rowColors[selectedCell.row as keyof typeof rowColors]?.primary}20`,
                    color: rowColors[selectedCell.row as keyof typeof rowColors]?.primary,
                    borderColor: `${rowColors[selectedCell.row as keyof typeof rowColors]?.primary}40`
                  }}
                >
                  {selectedCell.cell.status}
                </span>
                <span className="text-[10px] text-gray-500 font-mono">
                  {new Date().toISOString()}
                </span>
              </div>
              
              {/* DeepSeek Reasoning Log / FTSO Raw Data Tabs */}
              <div className="flex gap-2 mb-3">
                <button className="px-3 py-1 bg-cyan-500/20 text-cyan-400 text-[10px] font-mono rounded border border-cyan-500/40">
                  Reasoning Log
                </button>
                <button className="px-3 py-1 bg-gray-800 text-gray-400 text-[10px] font-mono rounded border border-gray-700 hover:bg-gray-700">
                  Raw Hex Data
                </button>
                <button className="px-3 py-1 bg-gray-800 text-gray-400 text-[10px] font-mono rounded border border-gray-700 hover:bg-gray-700">
                  FTSO Proof
                </button>
              </div>
              
              {/* Node Trace Explorer Content */}
              <div className="bg-black/60 rounded-lg p-4 border mb-4 font-mono text-xs overflow-x-auto max-h-[200px] overflow-y-auto"
                style={{ borderColor: `${rowColors[selectedCell.row as keyof typeof rowColors]?.primary}30` }}
              >
                <div className="text-[10px] mb-2 uppercase tracking-wider opacity-60" style={{ color: rowColors[selectedCell.row as keyof typeof rowColors]?.primary }}>
                  Node Trace Explorer
                </div>
                <pre className="text-gray-300 leading-relaxed">
{`> Initializing ${selectedCell.cell.label} verification...
> Fetching FTSO feed data...
> Feed ID: 0x014254432f555344000000000000000000000000
> Price: $${selectedCell.cell.data?.price || 'N/A'}
> Confidence: 98.7%
> Verification hash: ${selectedCell.cell.hexCode}
> DeepSeek analysis: ${selectedCell.cell.status === 'verified' ? 'Pattern match confirmed' : 'Anomaly detected'}
> Timestamp: ${new Date().toISOString()}
> Block: ${Math.floor(Math.random() * 10000000)}
> Latency: ${Math.floor(Math.random() * 50 + 20)}ms
> Status: ${selectedCell.cell.status.toUpperCase()}`}
                </pre>
              </div>
              
              {/* JSON Data Payload */}
              <div className="bg-black/50 rounded-lg p-4 border border-gray-700/50 mb-4">
                <div className="text-[10px] text-gray-500 font-mono mb-2 uppercase tracking-wider">Data Payload</div>
                <pre className="text-xs font-mono text-cyan-300 overflow-x-auto">
                  {JSON.stringify(selectedCell.cell.data, null, 2)}
                </pre>
              </div>
              
              {/* Mini Chart with Row Color */}
              <div className="bg-black/30 rounded-lg p-3 border mb-4"
                style={{ borderColor: `${rowColors[selectedCell.row as keyof typeof rowColors]?.primary}20` }}
              >
                <div className="text-[10px] font-mono mb-2 uppercase tracking-wider opacity-60" style={{ color: rowColors[selectedCell.row as keyof typeof rowColors]?.primary }}>
                  Micro-Monitor Trend
                </div>
                <div className="h-16">
                  <ResponsiveContainer width="100%" height="100%">
                    <AreaChart data={selectedCell.cell.miniChart?.map((v, i) => ({ i, v })) || []}>
                      <defs>
                        <linearGradient id={`modal-gradient-${selectedCell.cell.id}`} x1="0" y1="0" x2="0" y2="1">
                          <stop offset="0%" stopColor={rowColors[selectedCell.row as keyof typeof rowColors]?.primary} stopOpacity={0.4} />
                          <stop offset="100%" stopColor={rowColors[selectedCell.row as keyof typeof rowColors]?.secondary} stopOpacity={0} />
                        </linearGradient>
                      </defs>
                      <Area
                        type="monotone"
                        dataKey="v"
                        stroke={rowColors[selectedCell.row as keyof typeof rowColors]?.primary}
                        strokeWidth={2}
                        fill={`url(#modal-gradient-${selectedCell.cell.id})`}
                        isAnimationActive={true}
                      />
                    </AreaChart>
                  </ResponsiveContainer>
                </div>
              </div>
              
              {/* Footer */}
              <div className="mt-4 pt-4 border-t border-gray-700/50">
                <div className="flex justify-between items-center">
                  <div className="text-[10px] text-gray-500 font-mono">
                    Verification Hash: <span className="text-cyan-400">{selectedCell.cell.hexCode}</span>
                  </div>
                  <div className="text-[10px] font-mono uppercase tracking-wider" style={{ color: rowColors[selectedCell.row as keyof typeof rowColors]?.primary }}>
                    {rowColors[selectedCell.row as keyof typeof rowColors]?.name} • Layer {selectedCell.row + 1}
                  </div>
                </div>
              </div>
            </motion.div>
          </motion.div>
        )}
        
        {/* Emergency HITL Panel - Market Crash Simulation */}
        <AnimatePresence>
          {showEmergencyHITL && (
            <motion.div
              className="fixed inset-0 z-[100] flex items-center justify-center"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
            >
              {/* Backdrop with blur */}
              <motion.div 
                className="absolute inset-0 bg-black/70 backdrop-blur-md"
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                exit={{ opacity: 0 }}
                onClick={handleAbortCrash}
              />
              
              {/* Emergency Panel */}
              <motion.div
                className="relative z-10 w-[600px] bg-gradient-to-br from-[#1a0a0a] via-[#2d1810] to-[#1a0a0a] border-2 border-[#FF6B35] rounded-lg overflow-hidden shadow-[0_0_60px_rgba(255,107,53,0.5)]"
                initial={{ scale: 0.8, opacity: 0, y: 50 }}
                animate={{ scale: 1, opacity: 1, y: 0 }}
                exit={{ scale: 0.8, opacity: 0, y: 50 }}
                transition={{ type: 'spring', damping: 25, stiffness: 300 }}
                onClick={(e) => e.stopPropagation()}
              >
                {/* Top Alert Bar */}
                <div className="bg-[#FF3E3E] py-2 px-4 flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <div className="w-3 h-3 bg-white rounded-full animate-pulse" />
                    <span className="text-white font-mono text-xs font-bold tracking-wider">URGENT: RISK OVERRIDE</span>
                  </div>
                  <div className="text-white font-mono text-xs">
                    AUTO-ABORT IN: <span className="text-yellow-300 font-bold text-sm">{hitlCountdown}s</span>
                  </div>
                </div>
                
                {/* Main Content */}
                <div className="p-6">
                  {/* Title */}
                  <div className="text-center mb-6">
                    <h2 className="text-2xl font-bold text-[#FF6B35] font-mono mb-2">⚠ MARKET CRASH DETECTED</h2>
                    <p className="text-gray-400 text-sm">AI Safety Protocols Triggered</p>
                  </div>
                  
                  {/* Three Column Layout */}
                  <div className="grid grid-cols-3 gap-4 mb-6">
                    {/* Left: Agent Recommendation */}
                    <div className="bg-black/40 border border-[#FF6B35]/30 rounded-lg p-4">
                      <div className="text-[10px] text-[#FF6B35] font-mono mb-2 uppercase tracking-wider">AGENT RECOMMENDATION</div>
                      <div className="text-white font-bold text-lg mb-1">SELL ALL BTC</div>
                      <div className="text-[#FF3E3E] text-sm font-mono">CONVERT TO USDT</div>
                      <div className="mt-3 pt-3 border-t border-[#FF6B35]/20">
                        <div className="text-[10px] text-gray-500">AMOUNT</div>
                        <div className="text-white font-mono">{portfolio.btcValue.toLocaleString()} USDT worth</div>
                      </div>
                    </div>
                    
                    {/* Center: Risk Analysis */}
                    <div className="bg-black/40 border border-[#FF6B35]/30 rounded-lg p-4">
                      <div className="text-[10px] text-[#FF6B35] font-mono mb-2 uppercase tracking-wider">RISK ANALYSIS</div>
                      <div className="text-center mb-3">
                        <div className="text-3xl font-bold text-[#FF3E3E]">92</div>
                        <div className="text-[10px] text-gray-500">RISK SCORE</div>
                      </div>
                      <div className="text-xs text-gray-300 leading-relaxed">
                        "Price dropped ${simulatedPrice ? (96201 - simulatedPrice).toLocaleString() : '11,201'} below threshold. Stop-loss triggered. Immediate action required to preserve capital."
                      </div>
                      <div className="mt-2 text-[10px] text-[#FF6B35] font-mono">— DeepSeek Analysis</div>
                    </div>
                    
                    {/* Right: Action Buttons */}
                    <div className="flex flex-col gap-3">
                      <motion.button
                        className="flex-1 bg-gradient-to-r from-[#FF3E3E] to-[#FF6B35] border border-[#FF3E3E] rounded-lg flex flex-col items-center justify-center gap-1 group"
                        whileHover={{ scale: 1.02, boxShadow: '0 0 30px rgba(255,62,62,0.6)' }}
                        whileTap={{ scale: 0.98 }}
                        onClick={handleConfirmCrashSell}
                      >
                        <span className="text-white font-bold text-sm">CONFIRM SELL</span>
                        <span className="text-[10px] text-white/70">EXECUTE EMERGENCY EXIT</span>
                      </motion.button>
                      
                      <motion.button
                        className="h-12 bg-black/60 border border-gray-600 rounded-lg flex items-center justify-center gap-2 hover:bg-[#FF3E3E]/20 hover:border-[#FF3E3E]/50 transition-all"
                        whileHover={{ scale: 1.02 }}
                        whileTap={{ scale: 0.98 }}
                        onClick={handleAbortCrash}
                      >
                        <span className="text-gray-400 text-sm">ABORT</span>
                        <span className="text-[10px] text-gray-500">IGNORE WARNING</span>
                      </motion.button>
                    </div>
                  </div>
                  
                  {/* Bottom Info */}
                  <div className="bg-[#FF3E3E]/10 border border-[#FF3E3E]/30 rounded-lg p-3">
                    <div className="flex items-center gap-3">
                      <div className="w-8 h-8 rounded-full bg-[#FF3E3E]/20 flex items-center justify-center">
                        <span className="text-[#FF3E3E] text-lg">!</span>
                      </div>
                      <div>
                        <div className="text-[#FF6B35] text-xs font-bold">Market volatility exceeds safety limits</div>
                        <div className="text-gray-500 text-[10px]">Threshold: $90,000 | Current: ${simulatedPrice?.toLocaleString() || '85,000'}</div>
                      </div>
                    </div>
                  </div>
                </div>
                
                {/* Scanning Effect Overlay */}
                <motion.div
                  className="absolute inset-0 pointer-events-none"
                  style={{
                    background: 'linear-gradient(180deg, transparent 0%, rgba(255,107,53,0.1) 50%, transparent 100%)',
                  }}
                  animate={{
                    y: ['-100%', '100%'],
                  }}
                  transition={{
                    duration: 2,
                    repeat: Infinity,
                    ease: 'linear',
                  }}
                />
              </motion.div>
            </motion.div>
          )}
        </AnimatePresence>
      </AnimatePresence>
    </>
  );
}