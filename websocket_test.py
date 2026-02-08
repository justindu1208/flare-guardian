#!/usr/bin/env python3
"""
Simple WebSocket test script to verify connection is working
"""

import asyncio
import websockets
import json
from datetime import datetime

async def test_websocket():
    uri = "ws://localhost:8000/ws/swarm?client_id=test_client"
    
    try:
        async with websockets.connect(uri) as websocket:
            print("✅ Connected to WebSocket server")
            
            # Listen for messages
            async for message in websocket:
                try:
                    data = json.loads(message)
                    print(f"📥 Received: {data}")
                    
                    # Send a simple response
                    response = {
                        "message_type": "client_response",
                        "data": {"message": "Client received data"},
                        "timestamp": datetime.now().isoformat()
                    }
                    await websocket.send(json.dumps(response))
                    print("📤 Sent response")
                    
                except json.JSONDecodeError:
                    print(f"📥 Raw message: {message}")
                    
    except Exception as e:
        print(f"❌ Connection failed: {e}")

if __name__ == "__main__":
    print("Testing WebSocket connection...")
    asyncio.run(test_websocket())