// src/components/LanguageSelector.tsx
import React from "react";

export default function LanguageSelector({ languages, selected, onChange }: any) {
  return (
    <div>
      <label className="block mb-2 text-gray-700">Language</label>
      <select value={selected} onChange={(e)=>onChange(e.target.value)} className="w-full p-3 border rounded-lg">
        {Object.entries(languages).map(([code,label]) => <option key={code} value={code}>{label}</option>)}
      </select>
    </div>
  );
}
