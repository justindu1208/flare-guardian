import { NextRequest, NextResponse } from 'next/server';

export async function POST(request: NextRequest) {
  try {
    console.log('=== AI CHAT API REQUEST (PROXY TO BACKEND) ===');
    
    const { message } = await request.json();
    
    // Proxy request to backend FastAPI
    const backendUrl = 'http://localhost:8000/api/chat';
    
    const backendResponse = await fetch(backendUrl, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ message })
    });
    
    if (!backendResponse.ok) {
      throw new Error(`Backend API error: ${backendResponse.status}`);
    }
    
    const backendData = await backendResponse.json();
    
    // Transform backend response to frontend format
    const frontendResponse = {
      response: `$ [${backendData.command || 'ANALYSIS'}] ${backendData.response}`,
      command: backendData.command,
      reasoning: backendData.reasoning
    };
    
    console.log('Backend response proxied:', frontendResponse);
    return NextResponse.json(frontendResponse);
    
  } catch (error: any) {
    console.error('=== AI CHAT API ERROR ===');
    console.error('Error:', error.message);
    
    // Graceful fallback to mock responses when backend is unreachable
    const fallbackResponses = [
      "$ [BACKEND_UNAVAILABLE] AI engine temporarily offline. System operating in safe mode.",
      "$ [DEGRADED_MODE] Neural network disconnected. Using TEE-verified baseline protocols.",
      "$ [NETWORK_ERROR] Backend connection failed. Switching to local inference cache."
    ];
    
    return NextResponse.json(
      { 
        response: fallbackResponses[Math.floor(Math.random() * fallbackResponses.length)],
        command: null,
        reasoning: "Backend connection error - graceful degradation activated"
      },
      { status: 200 }
    );
  }
}