"use client";

import { ChangeEvent, FormEvent, useState } from "react";
import { BarChart3, FileSpreadsheet, Loader2, Play } from "lucide-react";

import { SectionHeader } from "@/components/SectionHeader";
import { API_BASE_URL, api } from "@/lib/api";
import type { AnalysisFile, AnalysisResult } from "@/types/api";

export default function AnalysisPage() {
  const [file, setFile] = useState<AnalysisFile | null>(null);
  const [question, setQuestion] = useState("Generate a concise summary and flag anomalies.");
  const [result, setResult] = useState<AnalysisResult | null>(null);
  const [busy, setBusy] = useState(false);

  async function upload(event: ChangeEvent<HTMLInputElement>) {
    const selected = event.target.files?.[0];
    if (!selected) return;
    const formData = new FormData();
    formData.append("file", selected);
    setBusy(true);
    try {
      setFile(await api.uploadCsv(formData));
      setResult(null);
    } finally {
      setBusy(false);
      event.target.value = "";
    }
  }

  async function run(event: FormEvent) {
    event.preventDefault();
    if (!file) return;
    setBusy(true);
    try {
      setResult(await api.runAnalysis(file.id, question));
    } finally {
      setBusy(false);
    }
  }

  return (
    <div>
      <SectionHeader
        title="Analysis"
        subtitle="Upload CSV files and run sandboxed Python analysis with pandas, numpy, and matplotlib."
        action={
          <label className="inline-flex h-9 cursor-pointer items-center gap-2 rounded bg-fern px-3 text-sm font-medium text-white">
            <FileSpreadsheet size={16} />
            Upload CSV
            <input className="hidden" type="file" accept=".csv" onChange={upload} />
          </label>
        }
      />
      <section className="grid gap-5 p-5 xl:grid-cols-[420px_1fr]">
        <div className="rounded border border-line bg-white p-4">
          <div className="mb-3 flex items-center gap-2 text-sm font-semibold">
            <BarChart3 size={17} className="text-coral" />
            Dataset
          </div>
          {file ? (
            <dl className="grid grid-cols-2 gap-3 text-sm">
              <div>
                <dt className="text-xs uppercase text-ink/45">Filename</dt>
                <dd className="mt-1 font-medium">{file.filename}</dd>
              </div>
              <div>
                <dt className="text-xs uppercase text-ink/45">Rows</dt>
                <dd className="mt-1 font-medium">{file.row_count.toLocaleString()}</dd>
              </div>
              <div>
                <dt className="text-xs uppercase text-ink/45">Columns</dt>
                <dd className="mt-1 font-medium">{file.column_count.toLocaleString()}</dd>
              </div>
              <div>
                <dt className="text-xs uppercase text-ink/45">Uploaded</dt>
                <dd className="mt-1 font-medium">{new Date(file.created_at).toLocaleDateString()}</dd>
              </div>
            </dl>
          ) : (
            <p className="text-sm text-ink/60">Upload a CSV to begin analysis.</p>
          )}
          <form onSubmit={run} className="mt-5 space-y-3">
            <textarea
              value={question}
              onChange={(event) => setQuestion(event.target.value)}
              className="min-h-28 w-full resize-none rounded border border-line p-3 text-sm outline-none focus:border-fern"
            />
            <button
              disabled={!file || busy}
              className="inline-flex h-10 items-center gap-2 rounded bg-ink px-3 text-sm font-medium text-white disabled:opacity-45"
            >
              {busy ? <Loader2 className="animate-spin" size={16} /> : <Play size={16} />}
              Run Analysis
            </button>
          </form>
        </div>
        <div className="space-y-5">
          <div className="rounded border border-line bg-white p-4">
            <h2 className="text-sm font-semibold">Result</h2>
            <p className="mt-3 whitespace-pre-wrap text-sm leading-6 text-ink/75">
              {result?.answer ?? "Analysis output will appear here."}
            </p>
          </div>
          {result?.charts.length ? (
            <div className="grid gap-4 md:grid-cols-2">
              {result.charts.map((chart) => {
                const filename = chart.split("/").pop();
                return (
                  <div key={chart} className="rounded border border-line bg-white p-3">
                    <img
                      className="h-auto w-full rounded border border-line"
                      src={`${API_BASE_URL}/analysis-artifacts/${file?.id}/${filename}`}
                      alt="Generated analysis chart"
                    />
                  </div>
                );
              })}
            </div>
          ) : null}
          {result ? (
            <div className="rounded border border-line bg-white p-4">
              <h2 className="text-sm font-semibold">Generated Code</h2>
              <pre className="mt-3 max-h-96 overflow-auto rounded bg-mist p-3 text-xs text-ink/75">
                {result.code}
              </pre>
            </div>
          ) : null}
        </div>
      </section>
    </div>
  );
}

