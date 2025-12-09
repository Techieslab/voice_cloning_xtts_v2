import React, { useEffect, useState } from "react";
import { motion } from "framer-motion";
import { Moon, Sun } from "lucide-react";

export default function Navbar() {
  const [dark, setDark] = useState(
    localStorage.getItem("theme") === "dark"
  );

  useEffect(() => {
    if (dark) {
      document.documentElement.classList.add("dark");
      localStorage.setItem("theme", "dark");
    } else {
      document.documentElement.classList.remove("dark");
      localStorage.setItem("theme", "light");
    }
  }, [dark]);

  return (
    <motion.div
      initial={{ opacity: 0, y: -20 }}
      animate={{ opacity: 1, y: 0 }}
      className="w-full p-4 flex justify-between items-center glass-card"
    >
      <h1 className="text-2xl font-bold">🎙 AI Voice Cloner</h1>

      <button
        onClick={() => setDark(!dark)}
        className="p-2 rounded-full bg-gray-200 dark:bg-gray-700"
      >
        {dark ? <Sun size={22} /> : <Moon size={22} />}
      </button>
    </motion.div>
  );
}
