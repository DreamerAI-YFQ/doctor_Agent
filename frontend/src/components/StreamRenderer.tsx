import * as React from "react";
import { cn } from "@/lib/utils";

interface StreamRendererProps {
  content: string;
  className?: string;
  speed?: number;
}

export function StreamRenderer({ content, className, speed = 30 }: StreamRendererProps) {
  const [displayed, setDisplayed] = React.useState("");
  const indexRef = React.useRef(0);

  React.useEffect(() => {
    indexRef.current = 0;
    setDisplayed("");

    const interval = setInterval(() => {
      if (indexRef.current < content.length) {
        setDisplayed(content.slice(0, indexRef.current + 1));
        indexRef.current += 1;
      } else {
        clearInterval(interval);
      }
    }, speed);

    return () => clearInterval(interval);
  }, [content, speed]);

  return (
    <span className={cn("whitespace-pre-wrap break-words", className)}>
      {displayed}
      <span className="animate-pulse">▋</span>
    </span>
  );
}
