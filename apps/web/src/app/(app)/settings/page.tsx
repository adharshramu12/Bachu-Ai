"use client";

import { useEffect, useMemo, useState } from "react";
import { CheckCircle2, Loader2, XCircle } from "lucide-react";

import { TopBar } from "@/components/shell/top-bar";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { useAiConfig, useTestAiConfig, useUpdateAiConfig } from "@/hooks/use-ai-config";

export default function SettingsPage() {
  const { data: config, isLoading } = useAiConfig();
  const update = useUpdateAiConfig();
  const test = useTestAiConfig();

  const [provider, setProvider] = useState("");
  const [model, setModel] = useState("");
  const [apiKey, setApiKey] = useState("");

  // Seed the form from the server config once it arrives.
  useEffect(() => {
    if (config && !provider) {
      setProvider(config.provider);
      setModel(config.model);
    }
  }, [config, provider]);

  const selected = useMemo(
    () => config?.providers.find((p) => p.id === provider),
    [config, provider],
  );

  function onProviderChange(id: string) {
    setProvider(id);
    const meta = config?.providers.find((p) => p.id === id);
    setModel(meta && meta.defaultModel !== "-" ? meta.defaultModel : "");
    setApiKey("");
  }

  function onSave() {
    update.mutate(
      { provider, model: model || null, apiKey: apiKey || null },
      { onSuccess: () => setApiKey("") },
    );
  }

  const result = test.data;

  return (
    <>
      <TopBar title="Settings" />
      <div className="flex-1 overflow-auto p-6">
        <div className="mx-auto max-w-2xl space-y-6">
          <Card>
            <CardHeader>
              <CardTitle className="text-base">AI provider</CardTitle>
              <CardDescription>
                Choose which model runs your organizations. Runs fully local with Ollama, or bring a
                key for NVIDIA NIM, OpenRouter, OpenAI, Anthropic, or Cerebras. Keys are stored only
                on this machine.
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-5">
              {isLoading || !config ? (
                <p className="text-sm text-muted-foreground">Loading…</p>
              ) : (
                <>
                  <div className="flex items-center justify-between rounded-lg border border-border bg-muted/40 px-3 py-2 text-sm">
                    <span className="text-muted-foreground">Currently running</span>
                    <span className="font-medium">{config.activeLabel}</span>
                  </div>

                  <div className="space-y-1.5">
                    <label className="text-sm font-medium" htmlFor="provider">
                      Provider
                    </label>
                    <select
                      id="provider"
                      value={provider}
                      onChange={(e) => onProviderChange(e.target.value)}
                      className="flex h-9 w-full rounded-md border border-input bg-transparent px-3 py-1 text-sm shadow-sm focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-ring"
                    >
                      {config.providers.map((p) => (
                        <option key={p.id} value={p.id}>
                          {p.label}
                          {p.requiresKey && !p.hasKey ? "  (needs key)" : ""}
                        </option>
                      ))}
                    </select>
                    {selected ? (
                      <p className="text-xs text-muted-foreground">{selected.notes}</p>
                    ) : null}
                  </div>

                  <div className="space-y-1.5">
                    <label className="text-sm font-medium" htmlFor="model">
                      Model
                    </label>
                    <Input
                      id="model"
                      value={model}
                      onChange={(e) => setModel(e.target.value)}
                      placeholder={selected?.defaultModel ?? ""}
                    />
                  </div>

                  {selected?.requiresKey ? (
                    <div className="space-y-1.5">
                      <label className="text-sm font-medium" htmlFor="apiKey">
                        API key
                      </label>
                      <Input
                        id="apiKey"
                        type="password"
                        value={apiKey}
                        onChange={(e) => setApiKey(e.target.value)}
                        placeholder={
                          selected.hasKey
                            ? "•••••••• (saved — leave blank to keep)"
                            : "Paste your key"
                        }
                      />
                    </div>
                  ) : null}

                  <div className="flex flex-wrap items-center gap-3 pt-1">
                    <Button onClick={onSave} disabled={update.isPending || !provider}>
                      {update.isPending ? <Loader2 className="h-4 w-4 animate-spin" /> : null}
                      Save
                    </Button>
                    <Button
                      variant="outline"
                      onClick={() =>
                        test.mutate({ provider, model: model || null, apiKey: apiKey || null })
                      }
                      disabled={test.isPending || !provider}
                    >
                      {test.isPending ? <Loader2 className="h-4 w-4 animate-spin" /> : null}
                      Test connection
                    </Button>
                    {update.isSuccess && !update.isPending ? (
                      <span className="text-xs text-emerald-400">Saved</span>
                    ) : null}
                  </div>

                  {result ? (
                    <div
                      className={`flex items-start gap-2 rounded-lg border px-3 py-2 text-sm ${
                        result.ok
                          ? "border-emerald-500/30 bg-emerald-500/10 text-emerald-300"
                          : "border-amber-500/30 bg-amber-500/10 text-amber-300"
                      }`}
                    >
                      {result.ok ? (
                        <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0" />
                      ) : (
                        <XCircle className="mt-0.5 h-4 w-4 shrink-0" />
                      )}
                      <span>{result.detail}</span>
                    </div>
                  ) : null}
                </>
              )}
            </CardContent>
          </Card>
        </div>
      </div>
    </>
  );
}
