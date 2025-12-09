import React from "react";
import { motion } from "framer-motion";

export default function GenerateButton({ onClick, disabled, loading }: any) {
  return (
    <motion.button
      whileTap={{ scale: 0.98 }}
      onClick={onClick}
      disabled={disabled}
      className={`w-full py-3 rounded-xl text-white font-semibold ${disabled ? "bg-gray-300" : "bg-indigo-600 hover:bg-indigo-700"}`}
    >
      {loading ? "Generating..." : "Generate Speech"}
    </motion.button>
  );
}
