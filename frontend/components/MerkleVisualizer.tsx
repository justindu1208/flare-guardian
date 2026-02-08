"use client";

import { useState, useEffect } from "react";
import clsx from "clsx";
import { ChevronDown, MoreHorizontal } from "lucide-react";

interface MerkleVisualizerProps {
  value?: string;
  className?: string;
}

interface NodeData {
  id: string;
  label: string;
  details: string[];
  hash: string;
}

export default function MerkleVisualizer({ 
  value = "$3,200", 
  className 
}: MerkleVisualizerProps) {
  const [isAnimating, setIsAnimating] = useState(false);
  const [openDropdown, setOpenDropdown] = useState<string | null>(null);
  
  // 节点详细数据
  const nodeData: Record<string, NodeData> = {
    'ftso': {
      id: 'ftso',
      label: 'FTSO PRICE',
      details: [
        'Current: $0.0231',
        '24h Change: +2.34%',
        'Confidence: 98.7%',
        'Sources: 15/15 nodes'
      ],
      hash: '0x7a8b...c3d4'
    },
    'fdc': {
      id: 'fdc',
      label: 'FDC ATTESTATION',
      details: [
        'Status: Verified',
        'Timestamp: 12:45:33 UTC',
        'Signatures: 7/7 collected',
        'Gas Used: 124,567'
      ],
      hash: '0x9f2e...a1b2'
    },
    'tee': {
      id: 'tee',
      label: 'TEE STATUS',
      details: [
        'Enclave: Active',
        'Attestation: Valid',
        'Version: v2.1.4',
        'Last Refresh: 5m ago'
      ],
      hash: '0xc4d5...e6f7'
    },
    'mcp': {
      id: 'mcp',
      label: 'MCP CONTEXT',
      details: [
        'Session: Active',
        'Tools: 12 loaded',
        'Memory: 2.4GB used',
        'Tokens: 8,432 consumed'
      ],
      hash: '0x1a2b...3c4d'
    }
  };

  // 模拟验证动画触发
  useEffect(() => {
    const timer = setTimeout(() => {
      setIsAnimating(true);
      setTimeout(() => setIsAnimating(false), 3000);
    }, 2000);
    
    return () => clearTimeout(timer);
  }, []);

  const toggleDropdown = (nodeId: string) => {
    setOpenDropdown(openDropdown === nodeId ? null : nodeId);
  };

  const getNodeDetails = (nodeId: string) => {
    return nodeData[nodeId] || null;
  };

  return (
    <div 
      className={clsx(
        "relative w-full min-w-[300px] max-w-[400px] h-[720px] mx-auto",
        "bg-gradient-to-br from-[#021a0d] via-[#001111] to-[#000000]",
        "border border-cyan-500/20 rounded-xl overflow-hidden",
        "shadow-2xl shadow-cyan-500/10",
        className
      )}
    >
      {/* 极暗网格叠加层 */}
      <div 
        className="absolute inset-0 opacity-5"
        style={{
          backgroundImage: `
            linear-gradient(rgba(0, 255, 255, 0.1) 1px, transparent 1px),
            linear-gradient(90deg, rgba(0, 255, 255, 0.1) 1px, transparent 1px)
          `,
          backgroundSize: "20px 20px"
        }}
      />

      {/* 头部价值显示 */}
      <div className="absolute left-4 top-4 z-10">
        <div className="font-bold text-3xl text-emerald-400 tracking-tight font-mono">
          {value}
        </div>
        <div className="text-emerald-600/80 text-sm font-mono mt-1">
          FLR Portfolio Value
        </div>
      </div>
      
      {/* Overflow 控制按钮 */}
      <div className="absolute right-4 top-4 z-10">
        <button className="text-cyan-500 hover:text-cyan-300 transition-colors">
          <MoreHorizontal className="h-5 w-5" />
        </button>
      </div>

      {/* SVG Merkle Tree */}
      <svg 
        width="100%" 
        height="100%" 
        viewBox="0 0 400 700"
        className="absolute inset-0"
      >
        <defs>
          {/* Glow 滤镜 */}
          <filter id="nodeGlow" x="-50%" y="-50%" width="200%" height="200%">
            <feGaussianBlur in="SourceAlpha" stdDeviation="4" result="blur" />
            <feFlood floodColor="#00ffff" floodOpacity="0.6" result="color" />
            <feComposite in="color" in2="blur" operator="in" result="glow" />
            <feBlend in="SourceGraphic" in2="glow" mode="screen" />
          </filter>

          {/* 验证路径渐变 */}
          <linearGradient id="verifyPath" x1="0%" y1="0%" x2="100%" y2="0%">
            <stop offset="0%" stopColor="#f59e0b" stopOpacity="0.8" />
            <stop offset="50%" stopColor="#fbbf24" stopOpacity="1" />
            <stop offset="100%" stopColor="#f59e0b" stopOpacity="0.8" />
          </linearGradient>

          {/* 呼吸动画 */}
          <style>{`
            @keyframes nodePulse {
              0%, 100% { opacity: 0.7; }
              50% { opacity: 1; }
            }
            .node-base {
              animation: nodePulse 4s ease-in-out infinite;
            }
          `}</style>
        </defs>

        {/* 连接线 - 普通路径 */}
        {/* Root 到 Left Branch */}
        <line 
          x1="200" y1="120" 
          x2="120" y2="220" 
          stroke="#008080" 
          strokeWidth="0.8"
          className="node-base"
        />
        {/* Root 到 Right Branch */}
        <line 
          x1="200" y1="120" 
          x2="280" y2="220" 
          stroke="#008080" 
          strokeWidth="0.8"
          className="node-base"
        />
        {/* Left Branch 到 Leaf 1 */}
        <line 
          x1="120" y1="220" 
          x2="60" y2="300" 
          stroke="#008080" 
          strokeWidth="0.8"
          className="node-base"
        />
        {/* Left Branch 到 Leaf 2 */}
        <line 
          x1="120" y1="220" 
          x2="140" y2="300" 
          stroke="#008080" 
          strokeWidth="0.8"
          className="node-base"
        />
        {/* Right Branch 到 Leaf 3 */}
        <line 
          x1="280" y1="220" 
          x2="220" y2="300" 
          stroke="#008080" 
          strokeWidth="0.8"
          className="node-base"
        />
        {/* Right Branch 到 Leaf 4 */}
        <line 
          x1="280" y1="220" 
          x2="300" y2="300" 
          stroke="#008080" 
          strokeWidth="0.8"
          className="node-base"
        />

        {/* 验证路径高亮 (FDC -> Root) */}
        {isAnimating && (
          <g>
            <path
              d="M140,300 L120,220 L200,120"
              fill="none"
              stroke="url(#verifyPath)"
              strokeWidth="1.5"
              strokeDasharray="8 4"
              filter="url(#nodeGlow)"
            >
              <animate
                attributeName="stroke-dashoffset"
                values="20;0"
                dur="1.5s"
                repeatCount="indefinite"
              />
            </path>
          </g>
        )}

        {/* 节点圆形 */}
        {/* Root Node */}
        <g className="node-base">
          <circle
            cx="200"
            cy="120"
            r="24"
            fill="#004444"
            stroke="#00ffff"
            strokeWidth="2"
            filter="url(#nodeGlow)"
          />
          <text
            x="200"
            y="120"
            textAnchor="middle"
            dominantBaseline="middle"
            fill="#e0ffe0"
            fontSize="9"
            fontWeight="bold"
            fontFamily="monospace"
          >
            STATE_ROOT
          </text>
        </g>

        {/* Left Branch Node */}
        <g className="node-base">
          <circle
            cx="120"
            cy="220"
            r="20"
            fill="#003333"
            stroke="#00d4ff"
            strokeWidth="1.5"
            filter="url(#nodeGlow)"
          />
          <text
            x="120"
            y="220"
            textAnchor="middle"
            dominantBaseline="middle"
            fill="#e0ffe0"
            fontSize="8"
            fontWeight="bold"
            fontFamily="monospace"
          >
            002.31
          </text>
        </g>

        {/* Right Branch Node */}
        <g className="node-base">
          <circle
            cx="280"
            cy="220"
            r="20"
            fill="#003333"
            stroke="#00d4ff"
            strokeWidth="1.5"
            filter="url(#nodeGlow)"
          />
          <text
            x="280"
            y="220"
            textAnchor="middle"
            dominantBaseline="middle"
            fill="#e0ffe0"
            fontSize="8"
            fontWeight="bold"
            fontFamily="monospace"
          >
            002.46
          </text>
        </g>

        {/* Leaf Nodes Row 1 */}
        {/* FTSO */}
        <g className="node-base cursor-pointer" onClick={() => toggleDropdown('ftso')}>
          <circle
            cx="60"
            cy="300"
            r="18"
            fill="#002222"
            stroke="#00cccc"
            strokeWidth="1.2"
            filter="url(#nodeGlow)"
          />
          <text
            x="60"
            y="300"
            textAnchor="middle"
            dominantBaseline="middle"
            fill="#e0ffe0"
            fontSize="7"
            fontWeight="bold"
            fontFamily="monospace"
          >
            FTSO
          </text>
          <foreignObject x="50" y="280" width="20" height="20" className="pointer-events-none">
            <ChevronDown className="h-3 w-3 text-cyan-400" />
          </foreignObject>
        </g>

        {/* FDC (验证路径起始点) */}
        <g className={`transition-all duration-300 cursor-pointer ${isAnimating ? 'scale-110' : ''}`} onClick={() => toggleDropdown('fdc')}>
          <circle
            cx="140"
            cy="300"
            r="18"
            fill={isAnimating ? "#442200" : "#002222"}
            stroke={isAnimating ? "#fbbf24" : "#00cccc"}
            strokeWidth="1.2"
            filter="url(#nodeGlow)"
          />
          <text
            x="140"
            y="300"
            textAnchor="middle"
            dominantBaseline="middle"
            fill="#e0ffe0"
            fontSize="7"
            fontWeight="bold"
            fontFamily="monospace"
          >
            FDC
          </text>
          <foreignObject x="130" y="280" width="20" height="20" className="pointer-events-none">
            <ChevronDown className="h-3 w-3 text-cyan-400" />
          </foreignObject>
        </g>

        {/* TEE */}
        <g className="node-base cursor-pointer" onClick={() => toggleDropdown('tee')}>
          <circle
            cx="220"
            cy="300"
            r="18"
            fill="#002222"
            stroke="#00cccc"
            strokeWidth="1.2"
            filter="url(#nodeGlow)"
          />
          <text
            x="220"
            y="300"
            textAnchor="middle"
            dominantBaseline="middle"
            fill="#e0ffe0"
            fontSize="7"
            fontWeight="bold"
            fontFamily="monospace"
          >
            TEE
          </text>
          <foreignObject x="210" y="280" width="20" height="20" className="pointer-events-none">
            <ChevronDown className="h-3 w-3 text-cyan-400" />
          </foreignObject>
        </g>

        {/* MCP */}
        <g className="node-base cursor-pointer" onClick={() => toggleDropdown('mcp')}>
          <circle
            cx="300"
            cy="300"
            r="18"
            fill="#002222"
            stroke="#00cccc"
            strokeWidth="1.2"
            filter="url(#nodeGlow)"
          />
          <text
            x="300"
            y="300"
            textAnchor="middle"
            dominantBaseline="middle"
            fill="#e0ffe0"
            fontSize="7"
            fontWeight="bold"
            fontFamily="monospace"
          >
            MCP
          </text>
          <foreignObject x="290" y="280" width="20" height="20" className="pointer-events-none">
            <ChevronDown className="h-3 w-3 text-cyan-400" />
          </foreignObject>
        </g>

        {/* Leaf Nodes Row 2 - Detailed Labels */}
        <g>
          <text
            x="60"
            y="340"
            textAnchor="middle"
            fill="#00ffff"
            fontSize="6"
            fontWeight="bold"
            fontFamily="monospace"
          >
            FTSO PRICE
          </text>
          <text
            x="60"
            y="350"
            textAnchor="middle"
            fill="#00aaaa"
            fontSize="5"
            fontFamily="monospace"
          >
            Proof Verified
          </text>
        </g>
        
        <g>
          <text
            x="140"
            y="340"
            textAnchor="middle"
            fill="#00ffff"
            fontSize="6"
            fontWeight="bold"
            fontFamily="monospace"
          >
            FDC DATA
          </text>
          <text
            x="140"
            y="350"
            textAnchor="middle"
            fill="#00aaaa"
            fontSize="5"
            fontFamily="monospace"
          >
            Attestation
          </text>
        </g>
        
        <g>
          <text
            x="220"
            y="340"
            textAnchor="middle"
            fill="#00ffff"
            fontSize="6"
            fontWeight="bold"
            fontFamily="monospace"
          >
            TEE STATUS
          </text>
          <text
            x="220"
            y="350"
            textAnchor="middle"
            fill="#00aaaa"
            fontSize="5"
            fontFamily="monospace"
          >
            0xabc123
          </text>
        </g>
        
        <g>
          <text
            x="300"
            y="340"
            textAnchor="middle"
            fill="#00ffff"
            fontSize="6"
            fontWeight="bold"
            fontFamily="monospace"
          >
            MCP CONTEXT
          </text>
          <text
            x="300"
            y="350"
            textAnchor="middle"
            fill="#00aaaa"
            fontSize="5"
            fontFamily="monospace"
          >
            Session Active
          </text>
        </g>
      </svg>

      {/* 底部验证状态 */}
      <div className="absolute bottom-4 left-1/2 transform -translate-x-1/2 z-10">
        <div className="flex items-center space-x-2">
          <span className="text-cyan-500 text-base">●</span>
          <span className="text-cyan-700/90 text-xs tracking-wider uppercase font-mono">
            Proof Verified by Flare FDC
          </span>
        </div>
      </div>
      
      {/* Dropdown Overlays */}
      {Object.entries(nodeData).map(([nodeId, data]) => (
        openDropdown === nodeId && (
          <div 
            key={nodeId}
            className="absolute z-20 bg-slate-900/95 backdrop-blur-lg border border-cyan-400/50 rounded-lg p-3 min-w-[200px] shadow-2xl shadow-cyan-500/20"
            style={{
              left: nodeId === 'ftso' ? '40px' : 
                    nodeId === 'fdc' ? '120px' : 
                    nodeId === 'tee' ? '200px' : '280px',
              top: '360px'
            }}
          >
            <div className="flex justify-between items-center mb-2">
              <h3 className="text-cyan-400 font-mono text-xs font-bold">{data.label}</h3>
              <button 
                onClick={() => setOpenDropdown(null)}
                className="text-gray-400 hover:text-white transition-colors text-sm"
              >
                ×
              </button>
            </div>
            <div className="text-gray-300 font-mono text-[10px] space-y-1 mb-2">
              {data.details.map((detail, idx) => (
                <div key={idx}>{detail}</div>
              ))}
            </div>
            <div className="pt-2 border-t border-cyan-500/20">
              <div className="text-[8px] text-cyan-500 font-mono uppercase tracking-wider">
                HASH: {data.hash}
              </div>
            </div>
          </div>
        )
      ))}
    </div>
  );
}