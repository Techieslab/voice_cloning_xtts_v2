import React, { useState } from "react";
import { motion } from "framer-motion";

export default function MainCard({ children }: { children: React.ReactNode }) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="glass-card p-8 rounded-2xl max-w-5xl mx-auto mt-10 shadow-2xl"
    >
      {children}
    </motion.div>
  );
}
