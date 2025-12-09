// src/components/AudioCard.tsx
import React, { useEffect, useRef } from "react";
import WaveSurfer from "wavesurfer.js";
import { motion } from "framer-motion";

export default function AudioCard({ audioUrl }: { audioUrl: string | null }) {
  const waveformRef = useRef<HTMLDivElement | null>(null);
  const wave = useRef<any>(null);

  useEffect(() => {
    if (!audioUrl || !waveformRef.current) return;

    wave.current = WaveSurfer.create({
      container: waveformRef.current,
      waveColor: "#8ab4f8",
      progressColor: "#4f46e5",
      cursorColor: "transparent",
      height: 80,
      // responsive: true,
    });

    wave.current.load(audioUrl);

    return () => {
      wave.current && wave.current.destroy();
    };
  }, [audioUrl]);

  if (!audioUrl) return null;

  return (
    <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="glass-card p-6 mt-6 rounded-xl">
      <h2 className="text-xl font-semibold mb-4">🔊 Generated Audio</h2>
      <div ref={waveformRef} className="w-full mt-3"></div>
      <audio controls className="mt-4 w-full">
        <source src={audioUrl} type="audio/wav" />
      </audio>
      <a className="inline-block mt-4 text-indigo-600" href={audioUrl} download="output.wav">Download WAV</a>
    </motion.div>
  );
}
