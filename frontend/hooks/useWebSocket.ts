import { useEffect, useState, useRef, useCallback } from 'react';

interface WebSocketMessage {
  type?: string;
  agent_name?: string;
  message_type?: string;
  data?: any;
  timestamp?: string;
  prices?: Record<string, number>;
  total_portfolio?: number;
  tee_report?: {
    hash: string;
    label: string;
    is_valid: boolean;
    status: string;
  };
  fdc_evidence?: string;
  swarm_state?: string;
  tee_shield?: string;
  connection_id?: string;
  status?: string;
  // Chat message properties
  id?: number;
  sender?: string;
  agent?: string;
  content?: string;
  model?: string;
  command?: string;
  error?: boolean;
}

// Circular buffer implementation
class CircularBuffer<T> {
  private buffer: T[];
  private size: number;
  private head: number;
  private count: number;

  constructor(size: number) {
    this.buffer = new Array(size);
    this.size = size;
    this.head = 0;
    this.count = 0;
  }

  push(item: T): void {
    this.buffer[this.head] = item;
    this.head = (this.head + 1) % this.size;
    if (this.count < this.size) {
      this.count++;
    }
  }

  toArray(): T[] {
    if (this.count < this.size) {
      return this.buffer.slice(0, this.count);
    }
    return [...this.buffer.slice(this.head), ...this.buffer.slice(0, this.head)];
  }

  get length(): number {
    return this.count;
  }
}

export function useWebSocket(url: string) {
  const [messages, setMessages] = useState<WebSocketMessage[]>([]);
  const [isConnected, setIsConnected] = useState(false);
  const [connectionAttempts, setConnectionAttempts] = useState(0);
  const [lastError, setLastError] = useState<string | null>(null);
  const [systemHalted, setSystemHalted] = useState(false);
  
  // Throttling refs
  const priceBuffer = useRef<CircularBuffer<number>>(new CircularBuffer(50));
  const lastChartUpdate = useRef<number>(Date.now());
  const lastPortfolioUpdate = useRef<number>(Date.now());
  const messageBuffer = useRef<WebSocketMessage[]>([]);
  
  // Throttled message processor
  const processMessages = useCallback(() => {
    if (messageBuffer.current.length === 0) return;
    
    const now = Date.now();
    const chartUpdateInterval = 5000; // 5 seconds
    const portfolioUpdateInterval = 2000; // 2 seconds
    
    let shouldUpdateChart = false;
    let shouldUpdatePortfolio = false;
    let latestPrice: number | null = null;
    
    // Process buffered messages
    const newMessages: WebSocketMessage[] = [];
    
    messageBuffer.current.forEach(msg => {
      // Handle price updates with throttling
      if (msg.message_type === 'price' && typeof msg.data?.price === 'number') {
        const price = msg.data.price;
        latestPrice = price;
        priceBuffer.current.push(price);
        
        // Check if it's time to update chart
        if (now - lastChartUpdate.current >= chartUpdateInterval) {
          shouldUpdateChart = true;
          lastChartUpdate.current = now;
        }
        
        // Check if it's time to update portfolio
        if (now - lastPortfolioUpdate.current >= portfolioUpdateInterval) {
          shouldUpdatePortfolio = true;
          lastPortfolioUpdate.current = now;
        }
      }
      
      // Pass through non-price messages immediately
      if (msg.message_type !== 'price') {
        newMessages.push(msg);
      }
    });
    
    // Add throttled price update if needed
    if (shouldUpdateChart && latestPrice !== null) {
      newMessages.push({
        message_type: 'throttled_price_chart',
        data: { price: latestPrice, chartData: priceBuffer.current.toArray() },
        timestamp: new Date().toISOString()
      });
    }
    
    if (shouldUpdatePortfolio && latestPrice !== null) {
      newMessages.push({
        message_type: 'throttled_price_portfolio',
        data: { price: latestPrice },
        timestamp: new Date().toISOString()
      });
    }
    
    if (newMessages.length > 0) {
      setMessages(prev => {
        // Keep only last 100 messages to prevent memory explosion
        const combined = [...prev, ...newMessages];
        return combined.slice(-100);
      });
    }
    
    // Clear buffer
    messageBuffer.current = [];
  }, []);

  useEffect(() => {
    let ws: WebSocket | null = null;
    let reconnectTimeout: NodeJS.Timeout | null = null;
    let messageProcessorInterval: NodeJS.Timeout | null = null;
    let isCleaningUp = false;

    const connect = () => {
      if (isCleaningUp) return;
      
      setConnectionAttempts(prev => prev + 1);
      
      try {
        // Close existing connection if any
        if (ws) {
          ws.close();
        }
        
        ws = new WebSocket(url);
        
        ws.onopen = () => {
          if (isCleaningUp) return;
          console.log(`WebSocket connected (attempt ${connectionAttempts + 1})`);
          setIsConnected(true);
          setLastError(null);
          setConnectionAttempts(0);
        };

        ws.onmessage = (event) => {
          if (isCleaningUp) return;
          try {
            const message: WebSocketMessage = JSON.parse(event.data);
            
            // Handle different message types from enhanced backend
            switch (message.type) {
              case 'connection_confirmed':
                console.log('[WS] Connection established with ID:', message.connection_id);
                break;
              
              case 'swarm_update':
                // Regular swarm data updates - check for TEE violations
                if (message.tee_report && message.tee_report.is_valid === false) {
                  console.warn('[CRITICAL] TEE integrity compromised. Execution halted.');
                  messageBuffer.current.push({
                    type: 'critical_alert',
                    message_type: 'tee_integrity_violation',
                    data: { message: '[CRITICAL] TEE integrity compromised. Execution halted.' },
                    timestamp: new Date().toISOString()
                  });
                }
                break;
              
              case 'heartbeat':
                // Heartbeat acknowledgment
                console.log('[WS] Heartbeat acknowledged:', message.timestamp);
                return; // Don't buffer heartbeat messages
              
              case 'test_broadcast':
                // Test broadcast message
                console.log('[WS] Test broadcast received:', message);
                break;
              
              default:
                // Handle legacy or unknown message types
                if (message.tee_report && message.tee_report.is_valid === false) {
                  console.warn('[CRITICAL] TEE integrity compromised. Execution halted.');
                  messageBuffer.current.push({
                    type: 'critical_alert',
                    message_type: 'tee_integrity_violation',
                    data: { message: '[CRITICAL] TEE integrity compromised. Execution halted.' },
                    timestamp: new Date().toISOString()
                  });
                }
                break;
            }
            
            // Buffer messages instead of processing immediately
            messageBuffer.current.push(message);
          } catch (error) {
            console.error('Error parsing WebSocket message:', error);
          }
        };

        ws.onclose = (event) => {
          if (isCleaningUp) return;
          console.log(`WebSocket disconnected: ${event.code} ${event.reason}`);
          setIsConnected(false);
          
          // Don't reconnect if cleaning up or too many failed attempts
          if (!isCleaningUp && connectionAttempts < 5) {
            const timeout = Math.min(1000 * Math.pow(2, connectionAttempts), 10000); // Exponential backoff
            console.log(`Attempting reconnect in ${timeout}ms...`);
            reconnectTimeout = setTimeout(connect, timeout);
          } else if (connectionAttempts >= 5) {
            setLastError('Maximum connection attempts reached');
            console.error('WebSocket: Giving up after 5 failed attempts');
            // Trigger SYSTEM_HALTED state
            setSystemHalted(true);
            window.dispatchEvent(new CustomEvent('systemHalted', { 
              detail: { reason: 'WebSocket connection failed after 5 attempts' } 
            }));
          }
        };

        ws.onerror = (error) => {
          if (isCleaningUp) return;
          const errorMsg = `WebSocket error: ${error instanceof Error ? error.message : 'Unknown error'}`;
          console.error(errorMsg);
          setLastError(errorMsg);
        };
        
      } catch (error) {
        const errorMsg = `WebSocket connection failed: ${error instanceof Error ? error.message : 'Unknown error'}`;
        console.error(errorMsg);
        setLastError(errorMsg);
        
        if (connectionAttempts < 5) {
          const timeout = Math.min(1000 * Math.pow(2, connectionAttempts), 10000);
          reconnectTimeout = setTimeout(connect, timeout);
        } else {
          // Trigger SYSTEM_HALTED state on persistent failure
          setSystemHalted(true);
          window.dispatchEvent(new CustomEvent('systemHalted', { 
            detail: { reason: 'WebSocket connection failed persistently' } 
          }));
        }
      }
    };

    // Only connect if we have a valid URL
    if (url) {
      connect();
    } else {
      setLastError('Invalid WebSocket URL');
      return;
    };
    
    // Process messages every 100ms
    messageProcessorInterval = setInterval(processMessages, 100);

    // Clean up on unmount
    return () => {
      isCleaningUp = true;
      
      if (ws) {
        ws.close(1000, 'Component unmounted');
        ws = null;
      }
      if (reconnectTimeout) {
        clearTimeout(reconnectTimeout);
        reconnectTimeout = null;
      }
      if (messageProcessorInterval) {
        clearInterval(messageProcessorInterval);
        messageProcessorInterval = null;
      }
    };
  }, [url, processMessages]);

  const getConnectionInfo = useCallback(() => ({
    isConnected,
    connectionAttempts,
    lastError,
    systemHalted
  }), [isConnected, connectionAttempts, lastError, systemHalted]);

  const sendMessage = useCallback((message: any) => {
    // This would typically send to a different endpoint or handle differently
    console.log('[WS] Sending message:', message);
  }, []);

  return { 
    messages, 
    isConnected, 
    connectionAttempts, 
    lastError, 
    systemHalted,
    getConnectionInfo,
    sendMessage
  };
};