import { useEffect, useRef, useCallback } from "react";
import { useConsultationStore, Message, SmartChip } from "@/store/consultation";
import { useAuthStore } from "@/store/auth";

const MAX_RETRIES = 10;
const BASE_DELAY = 1000;
const MAX_DELAY = 30000;
const HEARTBEAT_INTERVAL = 30000;
const PONG_TIMEOUT = 60000;

interface WebSocketMessage {
  type: "agent_stream" | "smart_chips" | "status" | "report" | "error" | "ping" | "pong";
  payload: Record<string, unknown>;
}

export function useWebSocket(sessionId: number) {
  const wsRef = useRef<WebSocket | null>(null);
  const retryCountRef = useRef(0);
  const retryTimeoutRef = useRef<ReturnType<typeof setTimeout> | null>(null);
  const heartbeatRef = useRef<ReturnType<typeof setInterval> | null>(null);
  const pongTimeoutRef = useRef<ReturnType<typeof setTimeout> | null>(null);
  const isManualDisconnect = useRef(false);

  const {
    addMessage,
    updateStreamingMessage,
    setSmartChips,
    setCurrentAgent,
    setIsStreaming,
    setIsConnected,
    setReport,
    queueOfflineMessage,
    flushOfflineQueue,
    isConnected,
  } = useConsultationStore();

  const token = useAuthStore((s) => s.token);

  const clearTimers = useCallback(() => {
    if (retryTimeoutRef.current) clearTimeout(retryTimeoutRef.current);
    if (heartbeatRef.current) clearInterval(heartbeatRef.current);
    if (pongTimeoutRef.current) clearTimeout(pongTimeoutRef.current);
  }, []);

  const resetRetry = useCallback(() => {
    retryCountRef.current = 0;
  }, []);

  const handlePongTimeout = useCallback(() => {
    console.warn("[WS] Pong timeout, reconnecting...");
    wsRef.current?.close();
  }, []);

  const startHeartbeat = useCallback(() => {
    clearTimers();
    heartbeatRef.current = setInterval(() => {
      if (wsRef.current?.readyState === WebSocket.OPEN) {
        wsRef.current.send(JSON.stringify({ type: "ping", payload: {} }));
        pongTimeoutRef.current = setTimeout(handlePongTimeout, PONG_TIMEOUT);
      }
    }, HEARTBEAT_INTERVAL);
  }, [clearTimers, handlePongTimeout]);

  const processMessage = useCallback(
    (data: WebSocketMessage) => {
      switch (data.type) {
        case "agent_stream": {
          const { id, token: tok, agentName, isFinal } = data.payload as {
            id: string;
            token: string;
            agentName: string;
            isFinal: boolean;
          };
          const existing = useConsultationStore.getState().messages.find(
            (m) => m.id === id
          );
          if (existing) {
            updateStreamingMessage(id, existing.content + tok);
          } else {
            addMessage({
              id,
              role: "agent",
              agentName: agentName as "western" | "tcm" | "system",
              content: tok,
              timestamp: Date.now(),
            });
          }
          if (isFinal) setIsStreaming(false);
          break;
        }
        case "smart_chips": {
          const chips = data.payload.chips as SmartChip[];
          setSmartChips(chips);
          break;
        }
        case "status": {
          const { agent, message } = data.payload as {
            agent: "western" | "tcm" | "system";
            message: string;
          };
          setCurrentAgent(agent);
          if (message) {
            addMessage({
              id: `status-${Date.now()}`,
              role: "agent",
              agentName: agent,
              content: message,
              timestamp: Date.now(),
            });
          }
          break;
        }
        case "report": {
          const report = data.payload as unknown as Parameters<
            typeof setReport
          >[0];
          setReport(report);
          break;
        }
        case "error": {
          const { code, message } = data.payload as {
            code: string;
            message: string;
          };
          console.error("[WS] Error:", code, message);
          setIsStreaming(false);
          break;
        }
        case "pong": {
          if (pongTimeoutRef.current) {
            clearTimeout(pongTimeoutRef.current);
            pongTimeoutRef.current = null;
          }
          break;
        }
      }
    },
    [addMessage, updateStreamingMessage, setSmartChips, setCurrentAgent, setIsStreaming, setReport]
  );

  const connect = useCallback(() => {
    if (!token || isManualDisconnect.current) return;
    if (retryCountRef.current >= MAX_RETRIES) {
      console.error("[WS] Max retries reached");
      return;
    }

    // 构建 WebSocket URL
    const protocol = window.location.protocol === "https:" ? "wss:" : "ws:";
    // 使用后端地址（localhost:8080）而不是前端地址（localhost:3000）
    const wsUrl = `${protocol}//localhost:8080/ws/consultation/${sessionId}?token=${encodeURIComponent(token)}`;

    console.log("[WS] Connecting to:", wsUrl);

    try {
      const ws = new WebSocket(wsUrl);
      wsRef.current = ws;

      ws.onopen = () => {
        console.log("[WS] Connected");
        retryCountRef.current = 0;
        setIsConnected(true);
        startHeartbeat();
        flushOfflineQueue();
      };

      ws.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data) as WebSocketMessage;
          processMessage(data);
        } catch (e) {
          console.error("[WS] Parse error:", e);
        }
      };

      ws.onerror = (err) => {
        console.error("[WS] Error:", err);
        console.error("[WS] Error type:", err.type);
        console.error("[WS] WebSocket readyState:", ws.readyState);
      };

      ws.onclose = () => {
        console.log("[WS] Disconnected");
        setIsConnected(false);
        clearTimers();
        wsRef.current = null;

        if (!isManualDisconnect.current) {
          const delay = Math.min(
            BASE_DELAY * Math.pow(2, retryCountRef.current),
            MAX_DELAY
          );
          retryCountRef.current += 1;
          console.log(`[WS] Reconnecting in ${delay}ms (attempt ${retryCountRef.current})`);
          retryTimeoutRef.current = setTimeout(connect, delay);
        }
      };
    } catch (e) {
      console.error("[WS] Connection error:", e);
    }
  }, [
    token,
    sessionId,
    setIsConnected,
    startHeartbeat,
    clearTimers,
    flushOfflineQueue,
    processMessage,
  ]);

  const disconnect = useCallback(() => {
    isManualDisconnect.current = true;
    clearTimers();
    if (retryTimeoutRef.current) {
      clearTimeout(retryTimeoutRef.current);
      retryTimeoutRef.current = null;
    }
    wsRef.current?.close();
    wsRef.current = null;
    setIsConnected(false);
  }, [clearTimers, setIsConnected]);

  const send = useCallback(
    (data: Record<string, unknown>) => {
      if (wsRef.current?.readyState === WebSocket.OPEN) {
        wsRef.current.send(JSON.stringify(data));
      } else {
        const offlineMsg: Message = {
          id: `offline-${Date.now()}`,
          role: "user",
          content: (data.payload as { text?: string })?.text || "",
          timestamp: Date.now(),
        };
        queueOfflineMessage(offlineMsg);
      }
    },
    [queueOfflineMessage]
  );

  useEffect(() => {
    if (sessionId && token) {
      isManualDisconnect.current = false;
      resetRetry();
      connect();
    }
    return () => {
      disconnect();
    };
  }, [sessionId, token, connect, disconnect, resetRetry]);

  return {
    isConnected,
    send,
    disconnect,
  };
}
