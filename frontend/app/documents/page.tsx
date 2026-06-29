"use client";

import { ChangeEvent, useEffect, useState } from "react";
import { FileUp, RefreshCw } from "lucide-react";

import { SectionHeader } from "@/components/SectionHeader";
import { api } from "@/lib/api";
import type { DocumentRecord } from "@/types/api";

export default function DocumentsPage() {
  const [documents, setDocuments] = useState<DocumentRecord[]>([]);
  const [busy, setBusy] = useState(false);

  async function load() {
    setDocuments(await api.documents());
  }

  useEffect(() => {
    load().catch(console.error);
  }, []);

  async function upload(event: ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0];
    if (!file) return;
    const formData = new FormData();
    formData.append("file", file);
    setBusy(true);
    try {
      await api.uploadDocument(formData);
      await load();
    } finally {
      setBusy(false);
      event.target.value = "";
    }
  }

  return (
    <div>
      <SectionHeader
        title="Documents"
        subtitle="Upload PDFs, DOCX files, and text documents for background RAG indexing."
        action={
          <div className="flex gap-2">
            <button onClick={load} className="h-9 w-9 rounded border border-line bg-white" aria-label="Refresh">
              <RefreshCw className="mx-auto" size={16} />
            </button>
            <label className="inline-flex h-9 cursor-pointer items-center gap-2 rounded bg-fern px-3 text-sm font-medium text-white">
              <FileUp size={16} />
              Upload
              <input className="hidden" type="file" accept=".pdf,.docx,.txt" onChange={upload} />
            </label>
          </div>
        }
      />
      <section className="p-5">
        <div className="overflow-hidden rounded border border-line bg-white">
          <table className="w-full min-w-[700px] border-collapse text-left text-sm">
            <thead className="bg-mist text-xs uppercase text-ink/50">
              <tr>
                <th className="px-4 py-3">File</th>
                <th className="px-4 py-3">Type</th>
                <th className="px-4 py-3">Status</th>
                <th className="px-4 py-3">Uploaded</th>
              </tr>
            </thead>
            <tbody>
              {documents.map((document) => (
                <tr key={document.id} className="border-t border-line">
                  <td className="px-4 py-3 font-medium">{document.filename}</td>
                  <td className="px-4 py-3 text-ink/65">{document.content_type}</td>
                  <td className="px-4 py-3">
                    <span className="rounded bg-mist px-2 py-1 text-xs font-medium text-ink/70">
                      {document.status}
                    </span>
                  </td>
                  <td className="px-4 py-3 text-ink/65">
                    {new Date(document.created_at).toLocaleString()}
                  </td>
                </tr>
              ))}
              {documents.length === 0 ? (
                <tr>
                  <td className="px-4 py-8 text-center text-ink/55" colSpan={4}>
                    {busy ? "Uploading..." : "No documents uploaded yet."}
                  </td>
                </tr>
              ) : null}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
}

