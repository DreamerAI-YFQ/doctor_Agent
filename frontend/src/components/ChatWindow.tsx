"use client";

import * as React from "react";
import { ScrollArea } from "./ui/scroll-area";
import { MessageBubble } from "./MessageBubble";
import { SmartChips } from "./SmartChips";
import { InputBar } from "./InputBar";
import { useConsultationStore } from "@/store/consultation";
import { SmartChip } from "@/store/consultation";
import { cn } from "@/lib/utils";
import { Badge } from "./ui/badge";

interface ChatWindowProps {
  onSend: (text: string) => void;
  onChipClick: (chip: SmartChip) => void;
  onImageUpload?: (file: File) => void;
  onVoiceStart?: () => void;
  onVoiceStop?: () => void;
  isRecording?: boolean;
  disabled?: boolean;
  className?: string;
}

export function ChatWindow({
  onSend,
  onChipClick,
  onImageUpload,
  onVoiceStart,
  onVoiceStop,
  isRecording,
  disabled,
  className,
}: ChatWindowProps) {
  const { messages, smartChips, currentAgent, isStreaming, isConnected } = useConsultationStore();
  const scrollRef = React.useRef<HTMLDivElement>(null);

  React.useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [messages]);

  const agentLabels: Record<string, { label: string; color: string }> = {
    western: { label: "西医模式", color: "bg-blue-100 text-blue-800 border-blue-200" },
    tcm: { label: "中医模式", color: "bg-green-100 text-green-800 border-green-200" },
    system: { label: "系统模式", color: "bg-[var(--color-secondary)] text-[var(--color-secondary-foreground)] border-[var(--color-border)]" },
  };

  return (
    <div className={cn("flex flex-col h-full bg-[var(--color-background)]", className)}>
      <div className="flex items-center gap-2 p-4 border-b-2 border-[var(--color-border)] bg-[var(--color-card)]">
        <h2 className="text-xl font-semibold text-[var(--color-foreground)]">问诊对话</h2>
        <Badge
          variant="outline"
          className={cn("text-sm", currentAgent && agentLabels[currentAgent]?.color)}
        >
          {currentAgent ? agentLabels[currentAgent]?.label : "未连接"}
        </Badge>
        <div className="ml-auto flex items-center gap-2">
          <div
            className={cn(
              "w-3 h-3 rounded-full",
              isConnected ? "bg-green-500 animate-pulse" : "bg-gray-400"
            )}
          />
          <span className="text-sm text-[var(--color-muted-foreground)]">
            {isConnected ? "已连接" : "未连接"}
          </span>
        </div>
      </div>

      <ScrollArea ref={scrollRef} className="flex-1 p-4">
        <div className="space-y-4">
          {messages.length === 0 && (
            <div className="flex flex-col items-center justify-center h-64 text-[var(--color-muted-foreground)]">
              <p className="text-lg mb-2">👋 欢迎使用乡医智守</p>
              <p className="text-base text-center max-w-md">
                请描述您的症状或选择下方的快捷短语，系统将为您进行中西医联合分析
              </p>
            </div>
          )}
          {messages.map((msg) => (
            <MessageBubble
              key={msg.id}
              message={msg}
              isStreaming={isStreaming && msg.id === messages[messages.length - 1]?.id}
            />
          ))}
        </div>
      </ScrollArea>

      <div className="p-4 border-t-2 border-[var(--color-border)] bg-[var(--color-card)]">
        <SmartChips
          chips={smartChips}
          onChipClick={onChipClick}
          className="mb-3"
        />
        <InputBar
          onSend={onSend}
          onImageUpload={onImageUpload}
          onVoiceStart={onVoiceStart}
          onVoiceStop={onVoiceStop}
          isRecording={isRecording}
          disabled={disabled || !isConnected}
          placeholder="请输入您的症状或问题..."
        />
      </div>
    </div>
  );
}
