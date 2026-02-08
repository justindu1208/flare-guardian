"use client";

import { Shield, Zap } from "lucide-react";

interface AdvancedHeaderProps {
  prices: { xrp: number; btc: number };
  systemStatus: { teeVerified: boolean; plasmaConnected: boolean };
  children?: React.ReactNode;
}

export default function AdvancedHeader({ prices, systemStatus, children }: AdvancedHeaderProps) {
  return (
    <header className="flex items-center justify-between border-b border-[#222] bg-[#050505] px-8 py-4 imc-panel relative overflow-hidden rounded-none">
      {/* Hacker-style background elements */}
      <div className="absolute inset-0 opacity-10">
        <div className="absolute top-0 left-0 w-full h-0.5 bg-primary animate-pulse"></div>
        <div className="absolute top-1/4 left-0 w-0.5 h-3/4 bg-primary/30"></div>
        <div className="absolute top-1/2 left-1/4 w-1/2 h-0.5 bg-primary/30"></div>
      </div>
      
      {/* Logo */}
      <div className="flex items-center gap-3 relative z-10">
        <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-primary/20 hack-glow">
          <Shield className="h-6 w-6 text-primary neon-text" />
        </div>
        <h1 className="text-2xl font-bold tracking-wider neon-text ascii-art">FLAREGUARDIAN</h1>
      </div>

      {/* Price Display */}
      <div className="flex items-center gap-2 relative z-10">
        <div id="price-display" className="animate-pulse font-mono text-3xl font-bold text-primary neon-text">
          ${prices.xrp.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
        </div>
        <div className="text-sm text-muted-foreground ascii-art">XRP/USD</div>
        {children && <div className="ml-4">{children}</div>}
      </div>

      {/* Status Indicators */}
      <div className="flex items-center gap-6 relative z-10">
        <div className="flex items-center gap-2">
          <div className={`h-2 w-2 rounded-full ${systemStatus.teeVerified ? 'bg-primary animate-pulse' : 'bg-muted'} hack-glow`} />
          <span className="text-sm ascii-art">TEE Verified</span>
          <div className={`ml-2 h-4 w-4 rounded-full border ${systemStatus.teeVerified ? 'border-primary' : 'border-muted'} hack-glow`} />
        </div>
        <div className="flex items-center gap-2">
          <div className={`h-2 w-2 rounded-full ${systemStatus.plasmaConnected ? 'bg-primary animate-pulse' : 'bg-muted'} hack-glow`} />
          <span className="text-sm ascii-art">Plasma Connected</span>
          <div className={`ml-2 h-4 w-4 rounded-full border ${systemStatus.plasmaConnected ? 'border-primary' : 'border-muted'} hack-glow`} />
        </div>
      </div>
    </header>
  );
}
