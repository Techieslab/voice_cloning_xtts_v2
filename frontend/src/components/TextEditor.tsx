import React from "react";
import { motion } from "framer-motion";

export default function TextEditor({ text, setText, handlePdfUpload }: any) {
  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      className="glass-card p-6 rounded-2xl"
    >
      <textarea
        className="w-full h-64 bg-transparent border border-gray-400 dark:border-gray-600 p-4 rounded-xl outline-none"
        value={text}
        onChange={(e) => setText(e.target.value)}
        placeholder="Type or paste text here..."
      />

      <label className="block mt-6 p-6 border-2 border-dashed rounded-xl cursor-pointer glass-card">
        <span className="text-gray-500 dark:text-gray-300">
          Upload PDF for auto-text extraction
        </span>
        <input
          type="file"
          accept="application/pdf"
          className="hidden"
          onChange={(e) =>
            e.target.files?.[0] && handlePdfUpload(e.target.files[0])
          }
        />
      </label>
    </motion.div>
  );
}
