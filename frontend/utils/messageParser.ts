// Message parser utility for humanizing evidence labels
interface EvidenceMessage {
  type: string;
  hash: string;
  is_valid?: boolean | null;
  timestamp?: string;
  [key: string]: any;
}

interface HumanizedEvidence {
  type: string;
  label: string;
  hash: string;
  isValid: boolean;
  timestamp?: string;
  displayText: string;
}

export const humanizeEvidenceLabel = (type: string): string => {
  const labelMap: Record<string, string> = {
    "FDC": "External Chain Evidence",
    "TEE": "Code Integrity (Enclave ID)",
    "AGENT": "AI Reasoning Trace"
  };
  
  return labelMap[type] || type;
};

export const parseEvidenceMessage = (message: EvidenceMessage): HumanizedEvidence => {
  const label = humanizeEvidenceLabel(message.type);
  
  return {
    type: message.type,
    label: label,
    hash: message.hash,
    isValid: message.is_valid === true || message.is_valid === undefined || message.is_valid === null,
    timestamp: message.timestamp,
    displayText: `${label}: ${message.hash.substring(0, 16)}...`
  };
};

export const isSystemCompromised = (message: EvidenceMessage): boolean => {
  // Check if the message indicates system compromise
  const isValid = message.is_valid;
  if (isValid === false) return true;
  if (message.type === "TEE" && isValid === false) return true;
  return false;
};