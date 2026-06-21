import * as React from "react";
import { SendHorizontal, Camera, Mic, Square } from "lucide-react";
import { cn } from "@/lib/utils";
import { Button } from "./ui/button";
import { Textarea } from "./ui/textarea";

interface InputBarProps {
  onSend: (text: string) => void;
  onImageUpload?: (file: File) => void;
  onVoiceStart?: () => void;
  onVoiceStop?: () => void;
  isRecording?: boolean;
  disabled?: boolean;
  placeholder?: string;
}

export function InputBar({
  onSend,
  onImageUpload,
  onVoiceStart,
  onVoiceStop,
  isRecording,
  disabled,
  placeholder = "请输入您的症状或问题...",
}: InputBarProps) {
  const [text, setText] = React.useState("");
  const fileInputRef = React.useRef<HTMLInputElement>(null);

  const handleSend = () => {
    if (text.trim() && !disabled) {
      onSend(text.trim());
      setText("");
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file && onImageUpload) {
      onImageUpload(file);
      e.target.value = "";
    }
  };

  return (
    <div className="flex items-end gap-2 p-4 border-t-2 border-[var(--color-border)] bg-[var(--color-card)] rounded-b-xl">
      {onImageUpload && (
        <>
          <input
            ref={fileInputRef}
            type="file"
            accept="image/*"
            capture="environment"
            onChange={handleFileChange}
            className="hidden"
          />
          <Button
            variant="outline"
            size="icon"
            onClick={() => fileInputRef.current?.click()}
            disabled={disabled}
            className="shrink-0"
            aria-label="上传图片"
          >
            <Camera className="h-6 w-6" />
          </Button>
        </>
      )}

      <div className="flex-1">
        <Textarea
          value={text}
          onChange={(e) => setText(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder={placeholder}
          disabled={disabled}
          className="min-h-[56px] max-h-32"
          rows={1}
        />
      </div>

      {onVoiceStart && onVoiceStop && (
        <Button
          variant={isRecording ? "destructive" : "outline"}
          size="icon"
          onClick={isRecording ? onVoiceStop : onVoiceStart}
          disabled={disabled}
          className={cn("shrink-0", isRecording && "animate-pulse")}
          aria-label={isRecording ? "停止录音" : "开始录音"}
        >
          <Mic className="h-6 w-6" />
        </Button>
      )}

      <Button
        onClick={handleSend}
        disabled={!text.trim() || disabled}
        size="icon"
        className="shrink-0 bg-[var(--color-primary)] hover:bg-[var(--color-primary)]/90"
        aria-label="发送消息"
      >
        {disabled ? (
          <Square className="h-5 w-5" />
        ) : (
          <SendHorizontal className="h-5 w-5" />
        )}
      </Button>
    </div>
  );
}
