import * as React from "react";
import { cn } from "@/lib/utils";
import { StreamRenderer } from "./StreamRenderer";
import { Badge } from "./ui/badge";
import { Message } from "@/store/consultation";

interface MessageBubbleProps {
  message: Message;
  isStreaming?: boolean;
}

const agentLabels: Record<string, string> = {
  western: "西医分析",
  tcm: "中医辨证",
  system: "系统助手",
};

const agentColors: Record<string, string> = {
  western: "bg-blue-50 border-blue-200 text-blue-900",
  tcm: "bg-green-50 border-green-200 text-green-900",
  system: "bg-[var(--color-secondary)] border-[var(--color-border)] text-[var(--color-foreground)]",
};

export function MessageBubble({ message, isStreaming }: MessageBubbleProps) {
  const isUser = message.role === "user";

  return (
    <div
      className={cn(
        "flex w-full",
        isUser ? "justify-end" : "justify-start"
      )}
    >
      <div
        className={cn(
          "max-w-[85%] rounded-2xl px-4 py-3 text-base",
          isUser
            ? "bg-[var(--color-primary)] text-[var(--color-primary-foreground)] rounded-br-md"
            : "rounded-bl-md border-2 bg-[var(--color-card)] text-[var(--color-foreground)]",
          !isUser && message.agentName && agentColors[message.agentName]
        )}
      >
        {!isUser && message.agentName && (
          <div className="mb-1">
            <Badge variant="secondary" className="text-xs font-medium">
              {agentLabels[message.agentName] || message.agentName}
            </Badge>
          </div>
        )}
        <div className="break-words whitespace-pre-wrap">
          {isStreaming ? (
            <StreamRenderer content={message.content} />
          ) : (
            message.content
          )}
        </div>
        <div
          className={cn(
            "mt-1 text-xs",
            isUser ? "text-right text-white/70" : "text-[var(--color-muted-foreground)]"
          )}
        >
          {new Date(message.timestamp).toLocaleTimeString("zh-CN", {
            hour: "2-digit",
            minute: "2-digit",
          })}
        </div>
      </div>
    </div>
  );
}
