// src/components/VoiceDropzone.tsx
import React, { useState } from "react";
import { useDropzone } from "react-dropzone";
import { motion } from "framer-motion";

export default function VoiceDropzone({ onFileSelect }: any) {
  const [fileName, setFileName] = useState<string | null>(null);

  const onDrop = (accepted: File[]) => {
    if (accepted.length > 0) {
      const file = accepted[0];
      setFileName(file.name);
      onFileSelect(file);
    }
  };

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { "audio/*": [] },
  });

  return (
    <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="mt-6">
      <div {...getRootProps()} className={`p-10 border-2 rounded-2xl cursor-pointer text-center transition glass-card ${isDragActive ? "border-indigo-500" : "border-gray-300"}`}>
        <input {...getInputProps()} />
        <p className="text-lg">
          {isDragActive ? "Drop your voice sample…" : "Drag & drop or click to upload reference voice"}
        </p>
      </div>

      {fileName && (
        <motion.p initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="text-green-500 mt-3 font-semibold">
          🎤 Uploaded: {fileName}
        </motion.p>
      )}
    </motion.div>
  );
}
