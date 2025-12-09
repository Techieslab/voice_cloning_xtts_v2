// src/App.tsx
import React, { useEffect, useRef, useState } from "react";
import Navbar from "./components/Navbar";
import MainCard from "./components/MainCard";
import TextEditor from "./components/TextEditor";
import VoiceDropzone from "./components/VoiceDropzone";
import LanguageSelector from "./components/LanguageSelector";
import AudioCard from "./components/AudioCard";
import GenerateButton from "./components/GenerateButton";
import { streamSSEPost } from "./utils/stream";
import axios from "axios";

export default function App() {
  const [text, setText] = useState("");
  const [language, setLanguage] = useState("en");
  const [languages, setLanguages] = useState<Record<string, string>>({});
  const [refFile, setRefFile] = useState<File | null>(null);
  const [audioUrl, setAudioUrl] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [progress, setProgress] = useState(0);
  const [statusMessage, setStatusMessage] = useState("");
  const finalServerPathRef = useRef<string | null>(null);

  // load languages from backend
  useEffect(() => {
    axios.get("http://localhost:8000/api/languages").then(r => {
      setLanguages(r.data);
      const first = Object.keys(r.data)[0];
      if (first) setLanguage(first);
    }).catch(() => {
      setLanguages({ en: "English" });
      setLanguage("en");
    });
  }, []);

  const handlePdfUpload = async (file: File) => {
    try {
      const form = new FormData();
      form.append("file", file);
      const res = await axios.post("http://localhost:8000/api/extract-pdf-text", form);
      setText(res.data.text || "");
    } catch (e) {
      alert("PDF upload failed: " + (e as any).message);
    }
  };

  // main generate using streaming endpoint
  const handleGenerate = async () => {
    if (!text.trim()) return alert("Please enter or upload text first");

    setAudioUrl(null);
    setLoading(true);
    setProgress(2);
    setStatusMessage("Preparing request...");

    const form = new FormData();
    form.append("text", text);
    form.append("language", language);
    form.append("translate_if_needed", "true");
    if (refFile) form.append("reference_voice", refFile);

    try {
      // stream events
      await streamSSEPost("http://localhost:8000/api/tts_stream", form, (ev) => {
        // handle events emitted by server
        if (!ev || typeof ev !== "object") return;

        if (ev.stage === "synth_chunk") {
          const pct = Math.round((ev.idx - 1) / ev.total * 80); // up to 80% for synth
          setProgress(5 + pct);
          setStatusMessage(`Synthesizing chunk ${ev.idx}/${ev.total}`);
        } else if (ev.stage === "chunk_done") {
          const pct = Math.round((ev.idx) / ev.total * 80);
          setProgress(5 + pct);
          setStatusMessage(`Chunk ${ev.idx}/${ev.total} complete`);
        } else if (ev.stage === "merging") {
          setProgress(88);
          setStatusMessage("Merging audio on server...");
        } else if (ev.stage === "done") {
          setProgress(100);
          setStatusMessage("Completed!");
          finalServerPathRef.current = ev.file; // server path on backend
          // build download URL - backend should serve the file path or provide a download endpoint
          // Here we assume file path is accessible under root; if not, you'll add a /api/download endpoint.
          const serverPath = ev.file.replace(/\\/g, "/");
          const url = "http://localhost:8000" + serverPath.replace(/^\/+/, "/");
          setAudioUrl(url);
        } else if (ev.stage === "error") {
          setStatusMessage("Error: " + (ev.detail || "unknown"));
          setLoading(false);
        }
      });

    } catch (err: any) {
      console.error("Stream failed", err);
      setStatusMessage("Stream failed: " + (err.message ?? err));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen">
      <Navbar />
      <div className="container px-6 py-8">
        <MainCard>
          <div className="grid lg:grid-cols-2 gap-6">
            <TextEditor text={text} setText={setText} handlePdfUpload={handlePdfUpload} />
            <div className="space-y-4">
              <LanguageSelector languages={languages} selected={language} onChange={setLanguage} />
              <VoiceDropzone onFileSelect={setRefFile} />
              <GenerateButton onClick={handleGenerate} disabled={!text.trim() || loading} loading={loading} />
            </div>
          </div>

          {loading && (
            <div className="glass-card mt-6 p-5 rounded-xl">
              <p className="text-lg font-medium mb-2">{statusMessage}</p>
              <div className="w-full bg-gray-300 dark:bg-gray-700 rounded-full h-3 overflow-hidden">
                <div
                  style={{ width: `${progress}%` }}
                  className="h-full bg-indigo-600 transition-all"
                />
              </div>
              <p className="text-sm text-gray-500 dark:text-gray-300 mt-2">{progress}%</p>
            </div>
          )}

          <AudioCard audioUrl={audioUrl} />
        </MainCard>
      </div>
    </div>
  );
}
