"use client";

import * as React from "react";
import { useRouter } from "next/navigation";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { ScrollArea } from "@/components/ui/scroll-area";
import { useAuthStore } from "@/store/auth";
import { apiRequest } from "@/lib/api";

interface ConsultationRecord {
  id: number;
  session_id: number;
  created_at: string;
  western?: Record<string, unknown>;
  tcm?: Record<string, unknown>;
  red_flags?: string[];
}

export default function RecordsPage() {
  const router = useRouter();
  const token = useAuthStore((s) => s.token);
  const [records, setRecords] = React.useState<ConsultationRecord[]>([]);
  const [loading, setLoading] = React.useState(false);

  React.useEffect(() => {
    if (!token) {
      router.push("/");
      return;
    }
    fetchRecords();
  }, [token, router]);

  const fetchRecords = async () => {
    if (!token) return;
    setLoading(true);
    try {
      const data = await apiRequest<ConsultationRecord[]>("/api/v1/report/list", {
        token,
      });
      setRecords(data);
    } catch (err) {
      console.error("Failed to fetch records:", err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-[var(--color-background)] p-4">
      <header className="mb-6 flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-[var(--color-foreground)]">诊疗记录</h1>
          <p className="text-base text-[var(--color-muted-foreground)] mt-1">
            查看历史问诊报告
          </p>
        </div>
        <Button
          className="btn-primary"
          onClick={() => router.push("/consultation")}
        >
          新建问诊
        </Button>
      </header>

      <ScrollArea className="h-[calc(100vh-200px)]">
        <div className="space-y-4">
          {loading ? (
            <div className="flex items-center justify-center h-64">
              <p className="text-[var(--color-muted-foreground)]">加载中...</p>
            </div>
          ) : records.length === 0 ? (
            <div className="flex flex-col items-center justify-center h-64 text-[var(--color-muted-foreground)]">
              <p className="text-lg mb-2">暂无诊疗记录</p>
              <Button onClick={() => router.push("/consultation")}>开始首次问诊</Button>
            </div>
          ) : (
            records.map((record: ConsultationRecord) => (
              <Card key={record.id} className="card-accessible">
                <CardHeader>
                  <div className="flex items-start justify-between">
                    <div>
                      <CardTitle className="text-xl">问诊 #{record.session_id}</CardTitle>
                      <CardDescription className="text-sm mt-1">
                        {new Date(record.created_at).toLocaleDateString("zh-CN", {
                          year: "numeric",
                          month: "long",
                          day: "numeric",
                          hour: "2-digit",
                          minute: "2-digit",
                        })}
                      </CardDescription>
                    </div>
                    {record.red_flags && record.red_flags.length > 0 && (
                      <Badge variant="destructive">⚠️ 预警</Badge>
                    )}
                  </div>
                </CardHeader>
                <CardContent>
                  <div className="space-y-2">
                    {record.western && (
                      <div className="p-3 bg-blue-50 rounded-lg border border-blue-200">
                        <p className="text-sm font-medium text-blue-800">西医诊断</p>
                        <p className="text-sm text-blue-700 mt-1">
                          {typeof record.western === "object" && record.western !== null
                            ? Object.entries(record.western).map(([k, v]) => `${k}: ${v}`).join(", ")
                            : String(record.western)}
                        </p>
                      </div>
                    )}
                    {record.tcm && (
                      <div className="p-3 bg-green-50 rounded-lg border border-green-200">
                        <p className="text-sm font-medium text-green-800">中医辨证</p>
                        <p className="text-sm text-green-700 mt-1">
                          {typeof record.tcm === "object" && record.tcm !== null
                            ? Object.entries(record.tcm).map(([k, v]) => `${k}: ${v}`).join(", ")
                            : String(record.tcm)}
                        </p>
                      </div>
                    )}
                  </div>
                  <Button
                    variant="outline"
                    className="w-full mt-4 btn-secondary"
                    onClick={() => alert(`查看报告 #${record.id}`)}
                  >
                    查看详情
                  </Button>
                </CardContent>
              </Card>
            ))
          )}
        </div>
      </ScrollArea>
    </div>
  );
}
