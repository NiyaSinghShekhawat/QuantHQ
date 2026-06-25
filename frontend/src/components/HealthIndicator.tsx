"use client";

import { useEffect, useState } from "react";
import { fetchHealth } from "@/lib/api";

export function HealthIndicator() {
  const [status, setStatus] = useState<"loading" | "ok" | "error">("loading");

  useEffect(() => {
    fetchHealth()
      .then(() => setStatus("ok"))
      .catch(() => setStatus("error"));
  }, []);

  const color =
    status === "ok" ? "bg-profit" : status === "error" ? "bg-loss" : "bg-muted";
  const label =
    status === "ok" ? "API Online" : status === "error" ? "API Offline" : "Checking...";

  return (
    <div className="flex items-center gap-2 text-sm text-muted">
      <span className={`h-2 w-2 rounded-full ${color}`} />
      <span>{label}</span>
    </div>
  );
}
