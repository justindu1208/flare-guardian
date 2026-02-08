# FlareGuardian Next.js Frontend - Setup Guide

## 🚀 Quick Start

### 1. Install Dependencies
```bash
cd frontend
npm install
```

### 2. Configure Backend Connection
Create `.env.local`:
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_WS_URL=ws://localhost:8000/ws/swarm
```

### 3. Run Development Server
```bash
npm run dev
```

Open [http://localhost:3000](http://localhost:3000)

---

## 📁 Project Structure

```
frontend/
├── app/
│   ├── layout.tsx           # Root layout
│   ├── page.tsx            # Dashboard page
│   └── globals.css         # Global styles
├── components/
│   ├── Dashboard.tsx        # Main dashboard component
│   ├── Sidebar.tsx         # Agent status sidebar
│   ├── Header.tsx          # FTSO price header
│   ├── ChatArea.tsx        # Streaming chat + components
│   └── cards/
│       ├── FactVerificationCard.tsx
│       ├── PriceChart.tsx
│       └── MerkleTreeViewer.tsx
├── lib/
│   ├── websocket.ts        # WebSocket client
│   └── utils.ts            # Utility functions
├── tailwind.config.ts
├── tsconfig.json
└── package.json
```

---

## 🎨 Design System

### Color Palette (Cyber-Sleek Dark)
- **Background**: `#050505`
- **Card**: `#0A0A0A`
- **Border**: `#222222`
- **Primary (Green)**: `#00FF88`
- **Destructive (Red)**: `#FF3366`
- **Muted**: `#888888`

### Typography
- **Font**: System font stack
- **Headings**: Bold, uppercase for section titles
- **Mono**: For code, hashes, technical data

### Animations
- **Pulse**: Green FTSO prices (2s infinite)
- **Slide In**: New messages (0.3s ease-out)
- **Glow**: Agent status indicators

---

## 🔌 WebSocket Integration

### Connect to Backend
```typescript
const ws = new WebSocket('ws://localhost:8000/ws/swarm?client_id=dashboard');

ws.onmessage = (event) => {
  const message = JSON.parse(event.data);
  
  switch(message.message_type) {
    case 'thought':
      // Display agent thinking
      break;
    case 'tool_call':
      // Show tool usage
      break;
    case 'decision':
      // Update risk status
      break;
    case 'alert':
      // Render alert + ui_metadata component
      break;
  }
};
```

### Generative UI Rendering
```typescript
// Backend sends:
{
  "message_type": "alert",
  "data": {
    "ui_metadata": {
      "component_name": "PriceChart",
      "props": {
        "data": [[0, 70000], [1, 63000]],
        "crashPoint": 1
      }
    }
  }
}

// Frontend renders:
<PriceChart data={props.data} crashPoint={props.crashPoint} />
```

---

## 🤖 Agent Status Display

### Sidebar Shows 4 Agents:

1. **Sentry (FTSO)** 
   - Icon: Eye
   - Status: Active/Idle/Error
   - Last Action: "Fetched BTC price: $70,056"

2. **Analyst (Gemini)**
   - Icon: Brain
   - Status: Analyzing/Idle
   - Last Action: "Risk assessment: 15/100"

3. **FDC Verifier**
   - Icon: Shield Check
   - Status: Verifying/Idle
   - Last Action: "Verified BTC tx with Merkle proof"

4. **Executor (Plasma)**
   - Icon: Zap
   - Status: Ready/Executing
   - Last Action: "Emergency transfer: 0xFAST_..."

---

## 📊 Header - FTSO Prices

### Pulsing Green Display
```tsx
<div className="flex gap-8">
  <div className="animate-pulse">
    <span className="text-primary font-mono text-xl">
      BTC: ${btcPrice.toFixed(2)}
    </span>
  </div>
  <div className="animate-pulse">
    <span className="text-primary font-mono text-xl">
      XRP: ${xrpPrice.toFixed(4)}
    </span>
  </div>
</div>
```

---

## 💬 Chat Area - Streaming + Components

### Message Types
1. **Agent Thoughts** - Text bubbles with agent avatar
2. **Tool Calls** - Code-style blocks showing parameters
3. **Alerts** - Red highlighted critical messages
4. **Generated Components** - Dynamic React components

### Component Rendering
```tsx
{message.ui_metadata && (
  <ComponentRenderer 
    component={message.ui_metadata.component_name}
    props={message.ui_metadata.props}
  />
)}
```

---

## 🛡️ Custom Components

### 1. FactVerificationCard
Shows FDC attestation with Merkle proof visualization.

**Props**:
- `attestation_id`: string
- `source_chain`: "BTC" | "XRP" | "DOGE"
- `verified`: boolean
- `merkle_proof`: { root, leaf, path }

### 2. PriceChart
Line chart showing FTSO price history with crash indicators.

**Props**:
- `data`: [timestamp, price][]
- `crashPoint`: number | null
- `symbol`: string

### 3. MerkleTreeViewer
Visual tree showing proof path from leaf to root.

**Props**:
- `rootHash`: string
- `leafHash`: string
- `proofPath`: string[]
- `verified`: boolean

---

## 🎯 Next Steps After Setup

1. **Run Backend**:
   ```bash
   cd ../
   $env:PYTHONPATH="$PWD/src"
   python -m flare_guardian.api.app
   ```

2. **Run Frontend**:
   ```bash
   cd frontend
   npm run dev
   ```

3. **Test WebSocket**:
   - Open dashboard at http://localhost:3000
   - Check browser console for WebSocket connection
   - Trigger crash simulation from UI

4. **Customize Components**:
   - Edit `components/cards/` for custom visualizations
   - Adjust theme in `tailwind.config.ts`
   - Add new agent types in `Sidebar.tsx`

---

## 📦 Dependencies

- **next**: 15.1.0 - React framework
- **react**: 19.0.0 - UI library
- **tailwindcss**: 3.4.1 - Styling
- **lucide-react**: 0.460.0 - Icons
- **class-variance-authority**: 0.7.1 - Component variants
- **clsx**: 2.1.1 - Class name utilities
- **tailwind-merge**: 2.5.5 - Tailwind class merging

---

## 🐛 Troubleshooting

### WebSocket Connection Failed
- Ensure FastAPI backend is running on port 8000
- Check CORS settings in backend
- Verify `NEXT_PUBLIC_WS_URL` in `.env.local`

### Type Errors
- Run `npm install` to install dependencies
- Restart TS server in IDE
- Check `tsconfig.json` paths configuration

### Styling Issues
- Clear `.next` cache: `rm -rf .next`
- Rebuild: `npm run build`
- Check Tailwind purge configuration

---

## 🚀 Production Deployment

### Build for Production
```bash
npm run build
npm start
```

### Environment Variables
```env
NEXT_PUBLIC_API_URL=https://api.flareguardian.com
NEXT_PUBLIC_WS_URL=wss://api.flareguardian.com/ws/swarm
```

### Docker Deployment
```dockerfile
FROM node:20-alpine
WORKDIR /app
COPY package*.json ./
RUN npm ci --only=production
COPY . .
RUN npm run build
EXPOSE 3000
CMD ["npm", "start"]
```

---

Ready for hackathon! 🎯
