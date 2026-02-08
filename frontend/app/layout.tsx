import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "FlareGuardian | AI Security Platform",
  description: "Real-time AI-powered emergency response system on Flare Network",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  // Check for performance mode in localStorage
  if (typeof window !== 'undefined') {
    const performanceMode = localStorage.getItem('performanceMode');
    const isReliabilityMode = performanceMode === 'reliability';
    
    return (
      <html lang="en" className="dark">
        <body className={`antialiased ${isReliabilityMode ? '' : 'scan-line-enhanced'}`}>
          <div className="matrix-bg"></div>
          <div className="grid-pattern fixed inset-0 -z-10"></div>
          {!isReliabilityMode && <div className="tee-shield-watermark">TEE SHIELD</div>}
          {children}
        </body>
      </html>
    );
  }
  
  // Server-side render
  return (
    <html lang="en" className="dark">
      <body className="antialiased scan-line-enhanced">
        <div className="matrix-bg"></div>
        <div className="grid-pattern fixed inset-0 -z-10"></div>
        <div className="tee-shield-watermark">TEE SHIELD</div>
        {children}
      </body>
    </html>
  );
}
