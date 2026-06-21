import { create } from "zustand";

export interface Message {
  id: string;
  role: "user" | "agent";
  agentName?: "western" | "tcm" | "system";
  content: string;
  timestamp: number;
}

export interface SmartChip {
  id: string;
  label: string;
  text: string;
}

export interface Report {
  sessionId: number;
  western?: Record<string, unknown>;
  tcm?: Record<string, unknown>;
  prescription?: Record<string, unknown>;
  redFlags?: string[];
}

interface ConsultationState {
  sessionId: number | null;
  messages: Message[];
  smartChips: SmartChip[];
  currentAgent: "western" | "tcm" | "system";
  isStreaming: boolean;
  isConnected: boolean;
  report: Report | null;
  offlineQueue: Message[];

  setSessionId: (id: number | null) => void;
  addMessage: (msg: Message) => void;
  updateStreamingMessage: (id: string, content: string) => void;
  setSmartChips: (chips: SmartChip[]) => void;
  setCurrentAgent: (agent: "western" | "tcm" | "system") => void;
  setIsStreaming: (streaming: boolean) => void;
  setIsConnected: (connected: boolean) => void;
  setReport: (report: Report | null) => void;
  queueOfflineMessage: (msg: Message) => void;
  flushOfflineQueue: () => void;
  clearMessages: () => void;
}

export const useConsultationStore = create<ConsultationState>((set) => ({
  sessionId: null,
  messages: [],
  smartChips: [],
  currentAgent: "system",
  isStreaming: false,
  isConnected: false,
  report: null,
  offlineQueue: [],

  setSessionId: (id) => set({ sessionId: id }),

  addMessage: (msg) =>
    set((state) => ({ messages: [...state.messages, msg] })),

  updateStreamingMessage: (id, content) =>
    set((state) => ({
      messages: state.messages.map((m) =>
        m.id === id ? { ...m, content } : m
      ),
    })),

  setSmartChips: (chips) => set({ smartChips: chips }),

  setCurrentAgent: (agent) => set({ currentAgent: agent }),

  setIsStreaming: (streaming) => set({ isStreaming: streaming }),

  setIsConnected: (connected) => set({ isConnected: connected }),

  setReport: (report) => set({ report }),

  queueOfflineMessage: (msg) =>
    set((state) => ({ offlineQueue: [...state.offlineQueue, msg] })),

  flushOfflineQueue: () =>
    set((state) => ({
      messages: [...state.messages, ...state.offlineQueue],
      offlineQueue: [],
    })),

  clearMessages: () => set({ messages: [], report: null }),
}));
