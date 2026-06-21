"use client";

import * as React from "react";
import { useRouter } from "next/navigation";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { useAuthStore } from "@/store/auth";

export default function ScreeningPage() {
  const router = useRouter();
  const token = useAuthStore((s) => s.token);

  React.useEffect(() => {
    if (!token) {
      router.push("/");
    }
  }, [token, router]);

  return (
    <div className="min-h-screen bg-[var(--color-background)] p-4">
      <header className="mb-6">
        <h1 className="text-3xl font-bold text-[var(--color-foreground)]">健康筛查</h1>
        <p className="text-base text-[var(--color-muted-foreground)] mt-1">
          常见老年疾病筛查量表
        </p>
      </header>

      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
        {screeningItems.map((item) => (
          <Card key={item.id} className="card-accessible">
            <CardHeader>
              <div className="flex items-start justify-between">
                <CardTitle className="text-xl">{item.title}</CardTitle>
                <Badge variant={item.badgeVariant as "default" | "secondary" | "destructive" | "outline" | "success" | "warning"}>
                  {item.badge}
                </Badge>
              </div>
              <CardDescription className="text-sm">{item.description}</CardDescription>
            </CardHeader>
            <CardContent>
              <Button
                className="w-full btn-secondary"
                variant="outline"
                onClick={() => alert(`即将打开: ${item.title}`)}
              >
                开始筛查
              </Button>
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  );
}

const screeningItems = [
  {
    id: "mmse",
    title: "认知功能筛查 (MMSE)",
    description: "简易精神状态检查表，用于评估记忆、注意力、语言等功能",
    badge: "推荐",
    badgeVariant: "success" as const,
  },
  {
    id: "ad8",
    title: "痴呆早期筛查 (AD8)",
    description: "用于早期发现认知障碍的简短筛查工具",
    badge: "常用",
    badgeVariant: "secondary" as const,
  },
  {
    id: "fall-risk",
    title: "跌倒风险评估",
    description: "评估老年人跌倒风险及预防措施",
    badge: "常规",
    badgeVariant: "secondary" as const,
  },
  {
    id: "depression",
    title: "抑郁自评量表 (PHQ-9)",
    description: "评估抑郁症状严重程度的自评问卷",
    badge: "推荐",
    badgeVariant: "success" as const,
  },
  {
    id: "nutrition",
    title: "营养风险筛查 (MNA)",
    description: "老年人营养状况评估工具",
    badge: "常规",
    badgeVariant: "secondary" as const,
  },
  {
    id: "sleep",
    title: "睡眠质量评估 (PSQI)",
    description: "评估过去一个月睡眠质量",
    badge: "可选",
    badgeVariant: "outline" as const,
  },
];
