"use client";

import * as React from "react";
import { useRouter } from "next/navigation";
import { ChatWindow } from "@/components/ChatWindow";
import { useConsultationStore, SmartChip, Message } from "@/store/consultation";
import { useAuthStore } from "@/store/auth";
import { useWebSocket } from "@/hooks/useWebSocket";
import { apiRequest } from "@/lib/api";

interface CreateSessionResponse {
  id: number;
  doctor_id: number;
  status: string;
}

export default function ConsultationPage() {
  const router = useRouter();
  const token = useAuthStore((s) => s.token);
  const { sessionId, setSessionId, isStreaming, clearMessages, addMessage } = useConsultationStore();
  const [isRecording, setIsRecording] = React.useState(false);
  const [isCreatingSession, setIsCreatingSession] = React.useState(false);
  const { isConnected, send, disconnect } = useWebSocket(sessionId || 0);

  React.useEffect(() => {
    if (!token) {
      router.push("/");
      return;
    }
    if (!sessionId) {
      createSession();
    }
    return () => {
      disconnect();
    };
  }, [token]);

  const createSession = async () => {
    if (!token || isCreatingSession) return;
    setIsCreatingSession(true);
    try {
      const data = await apiRequest<CreateSessionResponse>("/api/v1/consultation/sessions", {
        method: "POST",
        token,
        body: JSON.stringify({}),  // 发送空对象
      });
      setSessionId(data.id);
      clearMessages();
    } catch (err) {
      console.error("Failed to create session:", err);
      // 不要阻止用户，即使创建失败也继续
    } finally {
      setIsCreatingSession(false);
    }
  };

  const handleSend = (text: string) => {
    if (!sessionId) return;
    
    // 立即在 UI 中显示用户消息
    const userMessage: Message = {
      id: `user-${Date.now()}`,
      role: "user",
      content: text,
      timestamp: Date.now(),
    };
    addMessage(userMessage);
    
    // 发送到后端
    send({
      type: "user_message",
      payload: { text, sessionId },
    });
  };

  const handleChipClick = (chip: SmartChip) => {
    handleSend(chip.text);
  };

  const handleImageUpload = (file: File) => {
    console.log("Image upload:", file.name);
  };

  const handleVoiceStart = () => {
    setIsRecording(true);
  };

  const handleVoiceStop = () => {
    setIsRecording(false);
  };

  return (
    <div className="h-screen flex flex-col">
      <header className="flex items-center justify-between p-4 border-b-2 border-[var(--color-border)] bg-[var(--color-card)]">
        <h1 className="text-2xl font-bold text-[var(--color-foreground)]">乡医智守 - 问诊</h1>
        <div className="flex items-center gap-4">
          <button
            onClick={() => {
              disconnect();
              router.push("/");
            }}
            className="text-base text-[var(--color-muted-foreground)] hover:text-[var(--color-foreground)] transition-colors"
          >
            退出登录
          </button>
        </div>
      </header>

      <main className="flex-1 overflow-hidden">
        <ChatWindow
          onSend={handleSend}
          onChipClick={handleChipClick}
          onImageUpload={handleImageUpload}
          onVoiceStart={handleVoiceStart}
          onVoiceStop={handleVoiceStop}
          isRecording={isRecording}
          disabled={isStreaming}
        />
      </main>
    </div>
  );
}
