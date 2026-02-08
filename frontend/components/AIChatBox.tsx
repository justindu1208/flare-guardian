"use client";

import { useState, useRef, useEffect } from 'react';
import { Send, Bot, User, Loader2 } from 'lucide-react';

interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: string;  // Pre-formatted timestamp string to avoid hydration issues
}

interface AIChatBoxProps {
  onSimulateCrash?: (targetPrice: number) => void;
  onTriggerAnalysis?: (currentPrice: number) => void;
  onTriggerEmergencyExit?: () => void;
  currentPrice?: number;
}

export default function AIChatBox({ onSimulateCrash, onTriggerAnalysis, onTriggerEmergencyExit, currentPrice = 96201.50 }: AIChatBoxProps) {
  const [messages, setMessages] = useState<Message[]>([]);
  const [inputValue, setInputValue] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  // Initialize messages on client side only to avoid hydration mismatch
  useEffect(() => {
    const now = new Date();
    setMessages([{
      id: '1',
      role: 'assistant',
      content: '$ [ACCESS_GRANTED] KERNEL_CONNECTION_ESTABLISHED. System status: NORMAL. TEE: VERIFIED.\n\nI am Flare Guardian AI, your blockchain security orchestrator. I oversee the Agent Swarm (Sentry, Analyst, Guardrail, Executor) in real-time.\n\nMy three core capabilities:\n1. REAL-TIME STATUS QUERY: "Why was that transaction blocked?" → I explain FTSO volatility triggers\n2. DYNAMIC CONFIGURATION: "Increase risk threshold to 10%" → I sync changes across Swarm nodes\n3. TEE ATTESTATION: "How do I know you\'re not compromised?" → I provide cryptographic proof\n\nCurrent System State:\n- FTSO Prices: Live monitoring BTC/XRP/FLR\n- Swarm Status: 4 agents active\n- Security: TEE verified\n- Risk Threshold: Configurable\n\nAsk me anything about the current security posture.',
      timestamp: now.toLocaleTimeString()
    }]);
  }, []);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  // Parse crash simulation commands
  const parseCrashCommand = (input: string): number | null => {
    const lowerInput = input.toLowerCase();
    
    // Match patterns like:
    // "Simulate BTC drop to $80k"
    // "Simulate BTC drop to 80000"
    // "If BTC < $90k, what should we do?"
    // "crash to 85000"
    // "simulate market failure" -> auto 30% drop
    // "market crash"
    // "emergency sell"
    
    // Check for generic market failure commands (auto-trigger 30% drop)
    if (lowerInput.includes('simulate') && (lowerInput.includes('market') || lowerInput.includes('failure') || lowerInput.includes('crash'))) {
      return Math.floor(currentPrice * 0.7); // 30% drop
    }
    
    if (lowerInput.includes('emergency') && lowerInput.includes('sell')) {
      return Math.floor(currentPrice * 0.7); // 30% drop
    }
    
    const patterns = [
      /(?:simulate|crash).*?(?:btc|bitcoin).*?(?:drop|to|fall).*?\$?(\d+(?:k)?)/i,
      /(?:btc|bitcoin).*?(?:drop|fall|to).*?\$?(\d+(?:k)?)/i,
      /if\s+btc\s*[<]\s*\$?(\d+(?:k)?)/i,
    ];
    
    for (const pattern of patterns) {
      const match = lowerInput.match(pattern);
      if (match && match[1]) {
        let priceStr = match[1];
        // Handle "k" suffix (e.g., "80k" -> 80000)
        if (priceStr.toLowerCase().endsWith('k')) {
          return parseInt(priceStr) * 1000;
        }
        return parseInt(priceStr);
      }
    }
    
    return null;
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!inputValue.trim() || isLoading) return;

    const userMessage: Message = {
      id: Date.now().toString(),
      role: 'user',
      content: inputValue,
      timestamp: new Date().toLocaleTimeString()
    };

    setMessages(prev => [...prev, userMessage]);
    setInputValue('');
    setIsLoading(true);

    // Check for dangerous transaction -> trigger Emergency Exit button (Plasma)
    const lowerInput = inputValue.toLowerCase();
    if ((lowerInput.includes('dangerous') && lowerInput.includes('transaction')) || 
        lowerInput.includes('plasma') || 
        (lowerInput.includes('emergency') && lowerInput.includes('exit'))) {
      if (onTriggerEmergencyExit) {
        onTriggerEmergencyExit();
        
        const aiMessage: Message = {
          id: (Date.now() + 1).toString(),
          role: 'assistant',
          content: `$ [EMERGENCY_EXIT_TRIGGERED] DANGEROUS TRANSACTION DETECTED\n\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n🔴 THREAT: Unauthorized/suspicious transaction attempt detected\n🔴 ACTION: Emergency Exit button activated automatically\n🔴 STATUS: Initiating Plasma Evacuation...\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n[1] Guardrail-Shield → BLOCKING malicious transaction\n[2] TEE Enclave → Securing assets to cold wallet\n[3] Plasma L2 → Emergency evacuation route active\n\n💡 PROTECTION: All assets being secured to cold storage\n\nCheck the header Emergency Exit button for status...`,
          timestamp: new Date().toLocaleTimeString()
        };
        
        setMessages(prev => [...prev, aiMessage]);
        setIsLoading(false);
        return;
      }
    }
    
    // Check for crash simulation command (MARKET FAILURE = SELL ONLY, NO PLASMA)
    const crashPrice = parseCrashCommand(inputValue);
    
    if (crashPrice && crashPrice > 0 && crashPrice < 100000 && onSimulateCrash) {
      // Trigger crash simulation - SELLS BTC to USDT, NO Plasma/NO Emergency Exit
      onSimulateCrash(crashPrice);
      
      const aiMessage: Message = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: `$ [MARKET_FAILURE] SIMULATED CRASH DETECTED\n\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n⚠️  CRITICAL: Price collapsed to $${crashPrice.toLocaleString()}\n⚠️  THRESHOLD: Below safety limit ($72,000)\n⚠️  ACTION: Emergency SELL protocol activated\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n[1] AI Analyst → CRASH CONFIRMED (Confidence: 94%)\n[2] Guardrail → THRESHOLD VIOLATION DETECTED\n[3] Executor → STANDBY FOR EMERGENCY SELL\n\n💡 ESCAPE ROUTE: Converting all BTC → USDT immediately (NO Plasma)\n⏱️  TIMEOUT: 30 seconds to approve or auto-abort\n\nStand by for HITL emergency panel...`,
        timestamp: new Date().toLocaleTimeString()
      };
      
      setMessages(prev => [...prev, aiMessage]);
      setIsLoading(false);
      return;
    }
    
    // Check for AI analysis trigger command
    const analysisTriggers = ['analyze', 'analysis', 'what do you think', 'predict', 'forecast', 'trend'];
    const shouldTriggerAnalysis = analysisTriggers.some(trigger => 
      inputValue.toLowerCase().includes(trigger)
    );
    
    if (shouldTriggerAnalysis && onTriggerAnalysis) {
      // Trigger AI analysis
      onTriggerAnalysis(currentPrice);
      
      const aiMessage: Message = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: `$ [AI_ANALYSIS] TRIGGERING DEEPSEEK ANALYSIS...\n\nCurrent BTC Price: $${currentPrice.toLocaleString()}\nRequesting trend prediction and sentiment analysis...\n\n[STANDBY → ACTIVE] Truth Matrix Row 2 updating...`,
        timestamp: new Date().toLocaleTimeString()
      };
      
      setMessages(prev => [...prev, aiMessage]);
      // Continue to normal API call for full response
    }

    try {
      const response = await fetch('/api/chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          message: inputValue,
          history: messages.slice(-5) // Send last 5 messages for context
        })
      });

      if (!response.ok) {
        const errorText = await response.text();
        console.error('API Error Response:', errorText);
        throw new Error(`Failed to get AI response: ${response.status} ${response.statusText}`);
      }

      const data = await response.json();
      
      const aiMessage: Message = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: data.response,
        timestamp: new Date().toLocaleTimeString()
      };

      setMessages(prev => [...prev, aiMessage]);
    } catch (error) {
      console.error('Chat error:', error);
      const errorMessage: Message = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: '$ [ERROR] CONNECTION_INTERRUPTED. Please try again.',
        timestamp: new Date().toLocaleTimeString()
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const formatMessage = (content: string) => {
    return content.split('\n').map((line, index) => {
      // Style different log prefixes
      let className = "";
      if (line.startsWith('$')) {
        className = "text-green-400 font-mono";
      } else if (line.startsWith('LOG:') || line.startsWith('SECURITY_PROTOCOL:') || line.startsWith('FRAUD_DETECTION:') || line.startsWith('CONFIG_UPDATE:')) {
        className = "text-cyan-300 font-mono";
      } else if (line.startsWith('[') && line.includes(']')) {
        className = "text-purple-300 font-mono";
      }
      
      return (
        <div key={index} className={className}>
          {line}
        </div>
      );
    });
  };

  return (
    <div className="h-full flex flex-col bg-[#050505] border border-[#222] rounded-none imc-panel">
      <div className="text-xs text-muted-foreground ascii-art mb-2 px-2 pt-2">
        AI COMMAND TERMINAL
      </div>
      
      {/* Messages Container */}
      <div className="flex-1 overflow-y-auto px-2 pb-2 space-y-3">
        {messages.map((message) => (
          <div 
            key={message.id} 
            className={`flex gap-2 ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}
          >
            {message.role === 'assistant' && (
              <div className="flex-shrink-0 w-6 h-6 rounded-full bg-green-500/20 flex items-center justify-center">
                <Bot className="w-3 h-3 text-green-400" />
              </div>
            )}
            
            <div className={`max-w-[80%] rounded-lg px-3 py-2 ${
              message.role === 'user' 
                ? 'bg-blue-500/20 border border-blue-500/30' 
                : 'bg-[#111] border border-[#333]'
            }`}>
              <div className="text-xs font-mono">
                {formatMessage(message.content)}
              </div>
              <div className="text-[8px] text-gray-500 mt-1">
                {message.timestamp}
              </div>
            </div>
            
            {message.role === 'user' && (
              <div className="flex-shrink-0 w-6 h-6 rounded-full bg-blue-500/20 flex items-center justify-center">
                <User className="w-3 h-3 text-blue-400" />
              </div>
            )}
          </div>
        ))}
        
        {isLoading && (
          <div className="flex gap-2 justify-start">
            <div className="flex-shrink-0 w-6 h-6 rounded-full bg-green-500/20 flex items-center justify-center">
              <Bot className="w-3 h-3 text-green-400" />
            </div>
            <div className="bg-[#111] border border-[#333] rounded-lg px-3 py-2">
              <div className="flex items-center gap-2 text-xs">
                <Loader2 className="w-3 h-3 animate-spin text-green-400" />
                <span className="text-green-400 font-mono">PROCESSING...</span>
              </div>
            </div>
          </div>
        )}
        
        <div ref={messagesEndRef} />
      </div>
      
      {/* Input Form */}
      <form onSubmit={handleSubmit} className="flex gap-2 px-2 pb-2 border-t border-[#222] pt-2">
        <input
          type="text"
          value={inputValue}
          onChange={(e) => setInputValue(e.target.value)}
          placeholder="$ Enter command..."
          disabled={isLoading}
          className="flex-1 bg-transparent border border-[#333] rounded-none py-1 px-2 text-sm font-mono focus:outline-none focus:border-green-500 disabled:opacity-50"
        />
        <button
          type="submit"
          disabled={isLoading || !inputValue.trim()}
          className="px-3 py-1 bg-green-500/20 hover:bg-green-500/30 text-xs text-green-400 font-mono border border-green-500/30 rounded-none transition-colors disabled:opacity-30 disabled:cursor-not-allowed flex items-center gap-1"
        >
          {isLoading ? (
            <Loader2 className="w-3 h-3 animate-spin" />
          ) : (
            <Send className="w-3 h-3" />
          )}
          SEND
        </button>
      </form>
      
      {/* Status Indicator */}
      <div className="px-2 pb-1 text-[10px] text-gray-500 flex items-center justify-between border-t border-[#222] pt-1">
        <span>AI TERMINAL</span>
        <span className="flex items-center">
          <span className={`w-2 h-2 rounded-full mr-1 ${isLoading ? 'bg-yellow-500 animate-pulse' : 'bg-green-500'}`}></span>
          {isLoading ? 'PROCESSING' : 'READY'}
        </span>
      </div>
    </div>
  );
}